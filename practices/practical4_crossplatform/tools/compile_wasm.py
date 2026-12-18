"""Small teaching compiler: restricted C (int/void, locals, calls, while) to Wasm.
The two provided C sources are parsed with pycparser, not hardcoded as Wasm.
This is intentionally not a general-purpose C compiler.
"""
from pathlib import Path
import argparse
from pycparser import c_parser, c_ast

ROOT = Path(__file__).resolve().parents[1]
I32 = b'\x7f'

def uleb(n):
    if n < 0:
        raise ValueError("Negative unsigned LEB128")
    out = bytearray()
    while n >= 128:
        out.append((n & 127) | 128)
        n >>= 7
    out.append(n)
    return bytes(out)

def sleb(n):
    out = bytearray()
    while True:
        byte = n & 127
        n >>= 7
        done = (n == 0 and not byte & 64) or (n == -1 and byte & 64)
        out.append(byte if done else byte | 128)
        if done:
            return bytes(out)

def vector(items):
    items = list(items)
    return uleb(len(items)) + b''.join(items)

def name(s):
    data = s.encode('utf-8')
    return uleb(len(data)) + data

def section(i, body):
    return bytes([i]) + uleb(len(body)) + body

def type_name(node):
    if not isinstance(node, c_ast.TypeDecl):
        raise ValueError("Only int/void types are supported")
    words = node.type.names
    if words not in (['int'], ['void']):
        raise ValueError(f"Unsupported type: {words}")
    return words[0]

def signature(decl):
    node = decl.type
    if not isinstance(node, c_ast.FuncDecl):
        raise ValueError("Only functions can be declared globally")
    params = node.args.params if node.args else []
    if len(params) == 1 and type_name(params[0].type) == 'void':
        params = []
    if any(type_name(p.type) != 'int' for p in params):
        raise ValueError("Only int parameters are supported")
    return params, type_name(node.type)

class LocalCollector(c_ast.NodeVisitor):
    def __init__(self):
        self.decls = []
    def visit_Decl(self, node):
        if type_name(node.type) != 'int':
            raise ValueError("Only int locals are supported")
        self.decls.append(node)

class Function:
    def __init__(self, func, functions):
        self.functions = functions
        self.params, self.ret = signature(func.decl)
        collector = LocalCollector()
        collector.visit(func.body)
        self.locals = {}
        for decl in [*self.params, *collector.decls]:
            if decl.name in self.locals:
                raise ValueError("Shadowed variables are unsupported")
            self.locals[decl.name] = len(self.locals)
        self.local_count = len(collector.decls)
        self.body = func.body

    def expr(self, node):
        if isinstance(node, c_ast.Constant) and node.type == 'int':
            value = int(node.value, 10)
            if not -2**31 <= value < 2**31:
                raise ValueError("Constant outside i32")
            return b'\x41' + sleb(value)
        if isinstance(node, c_ast.ID):
            return b'\x20' + uleb(self.locals[node.name])
        if isinstance(node, c_ast.BinaryOp):
            ops = {'+': 0x6a, '-': 0x6b, '*': 0x6c, '/': 0x6d,
                   '==': 0x46, '!=': 0x47, '<': 0x48, '>': 0x4a,
                   '<=': 0x4c, '>=': 0x4e}
            return self.expr(node.left) + self.expr(node.right) + bytes([ops[node.op]])
        if isinstance(node, c_ast.UnaryOp) and node.op == '-':
            return b'\x41\x00' + self.expr(node.expr) + b'\x6b'
        if isinstance(node, c_ast.FuncCall):
            return self.call(node, want_value=True)
        raise ValueError(f"Unsupported expression: {type(node).__name__}")

    def call(self, node, want_value):
        index, argc, ret = self.functions[node.name.name]
        args = node.args.exprs if node.args else []
        if len(args) != argc or (want_value and ret != 'int'):
            raise ValueError("Invalid call")
        code = b''.join(self.expr(arg) for arg in args) + b'\x10' + uleb(index)
        return code + (b'\x1a' if not want_value and ret == 'int' else b'')

    def stmt(self, node):
        if isinstance(node, c_ast.Compound):
            return b''.join(self.stmt(n) for n in node.block_items or [])
        if isinstance(node, c_ast.Decl):
            return (self.expr(node.init) + b'\x21' + uleb(self.locals[node.name])
                    if node.init is not None else b'')
        if isinstance(node, c_ast.Assignment) and node.op == '=':
            return self.expr(node.rvalue) + b'\x21' + uleb(self.locals[node.lvalue.name])
        if isinstance(node, c_ast.Return):
            if (node.expr is None) != (self.ret == 'void'):
                raise ValueError("Return type mismatch")
            return (self.expr(node.expr) if node.expr is not None else b'') + b'\x0f'
        if isinstance(node, c_ast.While):
            # block { loop { if (!condition) break block; body; continue loop; } }
            return (b'\x02\x40\x03\x40' + self.expr(node.cond) +
                    b'\x45\x0d\x01' + self.stmt(node.stmt) +
                    b'\x0c\x00\x0b\x0b')
        if isinstance(node, c_ast.FuncCall):
            return self.call(node, want_value=False)
        raise ValueError(f"Unsupported statement: {type(node).__name__}")

    def compile(self):
        locals_decl = vector([uleb(self.local_count) + I32] if self.local_count else [])
        body = locals_decl + self.stmt(self.body) + b'\x0b'
        return uleb(len(body)) + body

def compile_c(source):
    tree = c_parser.CParser().parse(source)
    imports = [n for n in tree.ext if isinstance(n, c_ast.Decl)]
    definitions = [n for n in tree.ext if isinstance(n, c_ast.FuncDef)]
    if len(imports) + len(definitions) != len(tree.ext):
        raise ValueError("Unsupported global declaration")
    declarations = imports + [n.decl for n in definitions]
    types, functions, type_indices = [], {}, []
    for i, decl in enumerate(declarations):
        params, result = signature(decl)
        typ = b'\x60' + vector([I32] * len(params)) + vector([I32] if result == 'int' else [])
        if typ not in types:
            types.append(typ)
        type_indices.append(types.index(typ))
        if decl.name in functions:
            raise ValueError("Duplicate function")
        functions[decl.name] = (i, len(params), result)
    module = b'\x00asm\x01\x00\x00\x00' + section(1, vector(types))
    if imports:
        module += section(2, vector(name('env') + name(d.name) + b'\x00' + uleb(type_indices[i])
                                    for i, d in enumerate(imports)))
    module += section(3, vector(uleb(i) for i in type_indices[len(imports):]))
    module += section(7, vector(name(d.decl.name) + b'\x00' + uleb(len(imports) + i)
                                for i, d in enumerate(definitions)))
    module += section(10, vector(Function(d, functions).compile() for d in definitions))
    return module

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', nargs='*', type=Path,
                        default=[ROOT/'wasm/triangular.c', ROOT/'wasm/sum_input.c'])
    args = parser.parse_args()
    for source in args.source:
        target = source.with_suffix('.wasm')
        target.write_bytes(compile_c(source.read_text(encoding='utf-8')))
        print(f'{source.name} -> {target.name} ({target.stat().st_size} bytes)')

if __name__ == '__main__':
    main()
