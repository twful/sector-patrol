"""Fixed-width, portable binary format for the stack machine (task 9)."""
import struct
from pathlib import Path
from stack_vm import STACK_OPS, validate_code, MachineError

# Explicit opcodes are stable across versions of Python and operating systems.
OPCODES = {
    "push": 1, "pop": 2, "dup": 3, "add": 4, "sub": 5,
    "mul": 6, "div": 7, "get": 8, "put": 9, "load": 10,
    "store": 11, "j": 12, "jz": 13, "jpos": 14, "halt": 15,
}
NAMES = {code: name for name, code in OPCODES.items()}
MAGIC = b"SVM1"
HEADER = struct.Struct("<4sI")  # magic + instruction count
WORD = struct.Struct("<Bi")    # opcode uint8 + operand int32 little-endian
MAX_COUNT = 1_000_000


def save_code(path, code):
    code = [tuple(i) for i in code]
    validate_code(code)
    if len(code) > MAX_COUNT:
        raise MachineError("Too many instructions")
    result = bytearray(HEADER.pack(MAGIC, len(code)))
    for op, *args in code:
        operand = args[0] if args else 0
        if not -(2**31) <= operand < 2**31:
            raise MachineError("Operand does not fit int32")
        result.extend(WORD.pack(OPCODES[op], operand))
    Path(path).write_bytes(result)
    return bytes(result)


def load_code(path):
    data = Path(path).read_bytes()
    if len(data) < HEADER.size:
        raise MachineError("Truncated header")
    magic, count = HEADER.unpack_from(data)
    if magic != MAGIC:
        raise MachineError("Wrong binary file signature")
    if count > MAX_COUNT or len(data) != HEADER.size + count * WORD.size:
        raise MachineError("Invalid instruction count or file length")
    code = []
    for i in range(count):
        opcode, operand = WORD.unpack_from(data, HEADER.size + i * WORD.size)
        if opcode not in NAMES:
            raise MachineError(f"Unknown opcode {opcode}")
        name = NAMES[opcode]
        if STACK_OPS[name]:
            code.append((name, operand))
        elif operand == 0:
            code.append((name,))
        else:
            raise MachineError("Nonzero unused operand")
    validate_code(code)
    return code
