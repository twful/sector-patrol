"""Two-pass assembler for the one-address decimal machine (tasks 1-3)."""
import re

OPCODES = {
    "const": 0, "get": 1, "put": 2, "ld": 3, "st": 4,
    "add": 5, "sub": 6, "jpos": 7, "jz": 8, "j": 9, "halt": 10,
}
OP_BY_CODE = {code: name for name, code in OPCODES.items()}
ADDRESS_OPS = {"ld", "st", "add", "sub", "jpos", "jz", "j"}
NO_ARG_OPS = {"get", "put", "halt"}
MEM_SIZE = 1000
LABEL = re.compile(r"[A-Za-z_]\w*\Z")


class AssemblyError(ValueError):
    pass


def _integer(token):
    try:
        return int(token, 10)
    except ValueError:
        return None


def pass1(source):
    """Return symbol table and symbolic (opcode, operand) tuples."""
    symbols = {}
    intermediate = []

    for line_no, raw in enumerate(source.splitlines(), 1):
        parts = raw.split("#", 1)[0].split()
        if not parts:
            continue

        def fail(message):
            raise AssemblyError(f"Line {line_no}: {message}")

        # Accept the notation in the task (bare label) and label: notation.
        if parts[0].endswith(":") or parts[0].lower() not in OPCODES:
            token = parts.pop(0).removesuffix(":")
            if not LABEL.fullmatch(token) or token.lower() in OPCODES:
                fail(f"invalid label {token!r}")
            if token in symbols:
                fail(f"duplicate label {token!r}")
            if len(intermediate) >= MEM_SIZE:
                fail("label beyond memory")
            symbols[token] = len(intermediate)
        if not parts:
            continue
        op = parts.pop(0).lower()
        if op not in OPCODES:
            fail(f"unknown instruction {op!r}")
        if len(intermediate) >= MEM_SIZE:
            fail("program exceeds 1000 words")
        if op in NO_ARG_OPS:
            if parts:
                fail(f"{op} takes no argument")
            arg = 0
        elif op == "const":
            if len(parts) > 1:
                fail("const takes zero or one argument")
            arg = _integer(parts[0]) if parts else 0
            if arg is None:
                fail("const requires an integer")
            # const is stored as data, and this lab keeps nonnegative
            # 3-digit constants to match the given decimal encoding.
            if not 0 <= arg < MEM_SIZE:
                fail("const must be in 0..999")
        else:
            if len(parts) != 1:
                fail(f"{op} requires an address or label")
            arg = _integer(parts[0])
            if arg is None:
                arg = parts[0]
                if not LABEL.fullmatch(arg):
                    fail(f"invalid operand {arg!r}")
            elif not 0 <= arg < MEM_SIZE:
                fail("address must be in 0..999")
        intermediate.append((op, arg))
    return symbols, intermediate


def pass2(symbols, intermediate):
    """Replace label operands with the numeric addresses from pass 1."""
    resolved = []
    for address, (op, arg) in enumerate(intermediate):
        if isinstance(arg, str):
            if arg not in symbols:
                raise AssemblyError(f"Address {address}: undefined label {arg!r}")
            arg = symbols[arg]
        if type(arg) is not int or not 0 <= arg < MEM_SIZE:
            raise AssemblyError(f"Address {address}: operand out of range")
        resolved.append((op, arg))
    return resolved


def encode(resolved):
    """Decimal instruction word = opcode * 1000 + argument."""
    result = []
    for op, arg in resolved:
        if op not in OPCODES or type(arg) is not int or not 0 <= arg < MEM_SIZE:
            raise AssemblyError(f"Cannot encode {(op, arg)!r}")
        if op in NO_ARG_OPS and arg != 0:
            raise AssemblyError(f"{op} must have zero argument")
        result.append(OPCODES[op] * 1000 + arg)
    return result


def assemble(source):
    symbols, symbolic = pass1(source)
    resolved = pass2(symbols, symbolic)
    return encode(resolved)
