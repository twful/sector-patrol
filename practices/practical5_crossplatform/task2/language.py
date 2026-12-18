"""Task 2: JSON assembly language for the stack machine."""
import json
from uvm.model import Field, Spec, ISA, UVMError

ISA2 = ISA(6, [
    Spec("push", 24, 2, (Field("constant", 8),)),
    Spec("ld", 46, 5, (Field("address", 31),)),
    Spec("st", 38, 1, ()),
    Spec("pow", 61, 4, (Field("destination offset", 11), Field("source offset", 11))),
])

def parse(source):
    try:
        rows = json.loads(source)
    except json.JSONDecodeError as exc:
        raise UVMError(f"Invalid JSON: {exc}") from exc
    if not isinstance(rows, list):
        raise UVMError("Expected a JSON array")
    program = []
    for index, row in enumerate(rows):
        if not isinstance(row, dict) or set(row) != {"op", "args"} or not isinstance(row["args"], list):
            raise UVMError(f"Instruction {index}: expected object with op and args array")
        try:
            program.append(ISA2.instruction(row["op"], row["args"]))
        except UVMError as exc:
            raise UVMError(f"Instruction {index}: {exc}") from exc
    return program
