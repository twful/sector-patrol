"""Task 1: conventional mnemonic syntax and register instruction set."""
from uvm.model import Field, Spec, ISA, UVMError, parse_int

ISA1 = ISA(6, [
    Spec("ldi", 26, 6, (Field("destination register", 7), Field("constant", 27, True))),
    Spec("ld", 46, 6, (Field("destination register", 7), Field("address register", 7))),
    Spec("st", 49, 6, (Field("offset", 15), Field("address register", 7), Field("source register", 7))),
    Spec("abs", 59, 6, (Field("destination address register", 7), Field("source register", 7))),
])

def parse(source):
    program = []
    for line_no, line in enumerate(source.splitlines(), 1):
        line = line.split("#", 1)[0].split(";", 1)[0].strip()
        if not line:
            continue
        parts = line.split(None, 1)
        mnemonic = parts[0].lower()
        operands = parts[1].split(",") if len(parts) == 2 else []
        try:
            if mnemonic not in ISA1.by_name:
                raise UVMError(f"Unknown mnemonic: {mnemonic!r}")
            fields = ISA1.by_name[mnemonic].fields
            if len(operands) != len(fields):
                raise UVMError(f"{mnemonic}: expected {len(fields)} operands")
            args = [parse_int(token, allow_register="register" in f.name)
                    for token, f in zip(operands, fields)]
            program.append(ISA1.instruction(mnemonic, args))
        except UVMError as exc:
            raise UVMError(f"Line {line_no}: {exc}") from exc
    return program
