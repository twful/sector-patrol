"""Compile src/vm.c to WebAssembly.

Prefer a real Clang/wasm-ld toolchain. On hosts without that toolchain,
the small fallback compiler parses the restricted integer C subset used by
vm.c; it generates instructions from the AST, not a separate VM implementation.
The shipped module has no imports and is tested against the native library.
"""
from pathlib import Path
import argparse
import re
import shutil
import subprocess

ROOT=Path(__file__).resolve().parents[1]
EXPORTS=("vm_reset","vm_load_byte","vm_set_length","vm_read","vm_write","vm_run")

def uleb(n):
    if n<0: raise ValueError("Negative uleb")
    out=bytearray()
    while n>=128: out.append((n&127)|128); n>>=7
    out.append(n)
    return bytes(out)

def sleb(n):
    out=bytearray()
    while True:
        b=n&127; n>>=7
        done=(n==0 and not b&64) or (n==-1 and b&64)
        out.append(b if done else b|128)
        if done: return bytes(out)

def vec(items):
    items=list(items)
    return uleb(len(items))+b"".join(items)

def name(s):
    data=s.encode("utf-8")
    return uleb(len(data))+data

def section(n,data):
    return bytes([n])+uleb(len(data))+data

def iconst(n): return b"\x41"+sleb(n)
def local_get(n): return b"\x20"+uleb(n)
def local_set(n): return b"\x21"+uleb(n)
I32=b"\x7f"
EMPTY=b"\x40"

def fallback(source):
    from pycparser import c_parser,c_ast as A
    # The supported C subset has no string/character literals or preprocessor.
    if '"' in source or "'" in source:
        # Apostrophes inside comments are removed first.
        pass
    clean=re.sub(r"/\*[\s\S]*?\*/|//[^\n]*","",source)
    unit=c_parser.CParser().parse(clean)
    arrays, scalars, functions, types, signatures = {},{},{},[],[]
    next_addr=0

    def is_int(t):
        return isinstance(t,A.TypeDecl) and t.type.names==["int"]
    def params(decl):
        if not isinstance(decl.type,A.FuncDecl) or not is_int(decl.type.type):
            raise ValueError("Only int-returning functions are supported")
        p=decl.type.args.params if decl.type.args else []
        if len(p)==1 and isinstance(p[0].type,A.TypeDecl) and p[0].type.type.names==["void"]:
            return []
        if any(not is_int(d.type) or not d.name for d in p):
            raise ValueError("Only named int parameters are supported")
        return p

    definitions=[]
    for node in unit.ext:
        if isinstance(node,A.Decl):
            if node.init is not None: raise ValueError("Global initializers not supported")
            if isinstance(node.type,A.ArrayDecl) and is_int(node.type.type):
                count=int(node.type.dim.value)
                arrays[node.name]=next_addr
                next_addr+=count*4
            elif is_int(node.type):
                scalars[node.name]=len(scalars)
            else: raise ValueError("Unsupported global declaration")
        elif isinstance(node,A.FuncDef):
            p=params(node.decl)
            typ=b"\x60"+vec([I32]*len(p))+vec([I32])
            if typ not in types: types.append(typ)
            signatures.append(types.index(typ))
            functions[node.decl.name]=(len(definitions),len(p))
            definitions.append(node)
        else: raise ValueError("Unsupported top-level syntax")

    class Collect(A.NodeVisitor):
        def __init__(self): self.decls=[]
        def visit_Decl(self,node):
            if not is_int(node.type): raise ValueError("Only int locals supported")
            self.decls.append(node)

    class Compiler:
        def __init__(self, func):
            p=params(func.decl); c=Collect(); c.visit(func.body)
            self.locals={}
            for d in [*p,*c.decls]:
                if d.name in self.locals: raise ValueError("Shadowed locals unsupported")
                self.locals[d.name]=len(self.locals)
            self.nlocals=len(c.decls); self.body=func.body

        def address(self,node):
            if not isinstance(node.name,A.ID) or node.name.name not in arrays:
                raise ValueError("Only direct global arrays supported")
            return iconst(arrays[node.name.name])+self.expr(node.subscript)+iconst(4)+b"\x6c\x6a"

        def expr(self,n):
            if isinstance(n,A.Constant) and n.type=="int":
                return iconst(int(n.value,0))
            if isinstance(n,A.ID):
                if n.name in self.locals: return local_get(self.locals[n.name])
                return b"\x23"+uleb(scalars[n.name])
            if isinstance(n,A.ArrayRef):
                return self.address(n)+b"\x28\x02\x00"
            if isinstance(n,A.UnaryOp):
                if n.op=="-": return iconst(0)+self.expr(n.expr)+b"\x6b"
                if n.op=="!": return self.expr(n.expr)+b"\x45"
                raise ValueError("Unsupported unary op "+n.op)
            if isinstance(n,A.BinaryOp):
                if n.op=="||":
                    return self.expr(n.left)+b"\x04\x7f"+iconst(1)+b"\x05"+self.expr(n.right)+b"\x45\x45\x0b"
                if n.op=="&&":
                    return self.expr(n.left)+b"\x04\x7f"+self.expr(n.right)+b"\x45\x45\x05"+iconst(0)+b"\x0b"
                ops={"+":0x6a,"-":0x6b,"*":0x6c,"/":0x6d,"%":0x6f,"&":0x71,
                     "|":0x72,"^":0x73,"==":0x46,"!=":0x47,"<":0x48,">":0x4a,
                     "<=":0x4c,">=":0x4e}
                return self.expr(n.left)+self.expr(n.right)+bytes([ops[n.op]])
            if isinstance(n,A.FuncCall):
                index,argc=functions[n.name.name]
                args=n.args.exprs if n.args else []
                if len(args)!=argc: raise ValueError("Wrong argument count")
                return b"".join(self.expr(arg) for arg in args)+b"\x10"+uleb(index)
            raise ValueError(f"Unsupported expression: {type(n).__name__}")

        def assign(self,target,value):
            if isinstance(target,A.ID):
                if target.name in self.locals:
                    return value+local_set(self.locals[target.name])
                return value+b"\x24"+uleb(scalars[target.name])
            if isinstance(target,A.ArrayRef):
                return self.address(target)+value+b"\x36\x02\x00"
            raise ValueError("Unsupported assignment target")

        def stmt(self,n):
            if isinstance(n,A.Compound):
                return b"".join(self.stmt(s) for s in n.block_items or [])
            if isinstance(n,A.Decl):
                return (self.expr(n.init)+local_set(self.locals[n.name])) if n.init is not None else b""
            if isinstance(n,A.Assignment) and n.op=="=":
                return self.assign(n.lvalue,self.expr(n.rvalue))
            if isinstance(n,A.Return):
                return self.expr(n.expr)+b"\x0f"
            if isinstance(n,A.If):
                code=self.expr(n.cond)+b"\x04"+EMPTY+self.stmt(n.iftrue)
                if n.iffalse is not None: code+=b"\x05"+self.stmt(n.iffalse)
                return code+b"\x0b"
            if isinstance(n,A.While):
                return (b"\x02\x40\x03\x40"+self.expr(n.cond)+b"\x45\x0d\x01"+
                        self.stmt(n.stmt)+b"\x0c\x00\x0b\x0b")
            if isinstance(n,A.FuncCall): return self.expr(n)+b"\x1a"
            raise ValueError(f"Unsupported statement: {type(n).__name__}")

        def compile(self):
            locals_decl=vec([uleb(self.nlocals)+I32] if self.nlocals else [])
            # All C functions here return explicitly; falling through is invalid.
            body=locals_decl+self.stmt(self.body)+b"\x00\x0b"
            return uleb(len(body))+body

    binary=b"\x00asm\x01\x00\x00\x00"
    binary+=section(1,vec(types))
    binary+=section(3,vec(uleb(t) for t in signatures))
    pages=max(1,(next_addr+65535)//65536)
    binary+=section(5,vec([b"\x00"+uleb(pages)]))
    binary+=section(6,vec([I32+b"\x01"+iconst(0)+b"\x0b" for _ in scalars]))
    binary+=section(7,vec([name(n)+b"\x00"+uleb(functions[n][0]) for n in EXPORTS]+
                          [name("memory")+b"\x02\x00"]))
    binary+=section(10,vec(Compiler(f).compile() for f in definitions))
    return binary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"build/vm.wasm")
    parser.add_argument("--compiler",choices=("auto","clang","subset"),default="auto")
    args=parser.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    source=ROOT/"src/vm.c"
    standard=args.compiler=="clang" or (args.compiler=="auto" and shutil.which("clang") and shutil.which("wasm-ld"))
    if standard:
        command=["clang","--target=wasm32","-O2","-ffreestanding","-fno-builtin","-nostdlib",
                 "-Wl,--no-entry","-Wl,--export-memory","-Wl,--strip-all"]
        command+=["-Wl,--export="+n for n in EXPORTS]
        subprocess.run([*command,str(source),"-o",str(args.output)],check=True)
        print("Compiled with Clang/wasm-ld")
    else:
        try:
            args.output.write_bytes(fallback(source.read_text(encoding="utf-8")))
        except ImportError as exc:
            raise SystemExit("Install pycparser for fallback (python -m pip install pycparser), or use Clang/wasm-ld.") from exc
        print("Compiled with restricted C-to-Wasm fallback (pycparser AST)")
    print(f"{args.output}: {args.output.stat().st_size} bytes")

if __name__=="__main__":
    main()
