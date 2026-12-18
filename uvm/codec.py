"""Little-endian UVM binary encoding/decoding from the specification."""
from uvm.model import UVMError, Instruction

def encode_instruction(instruction, isa):
    spec = instruction.spec
    if isa.by_opcode.get(spec.opcode) != spec:
        raise UVMError("Instruction does not belong to this machine")
    word = spec.opcode
    shift = isa.opcode_bits
    for field, value in zip(spec.fields, instruction.args):
        word |= field.to_bits(value) << shift
        shift += field.bits
    return word.to_bytes(spec.size, "little")

def assemble(program, isa):
    return b"".join(encode_instruction(i, isa) for i in program)

def decode_at(read_byte, pc, end, isa):
    if not 0 <= pc < end:
        raise UVMError(f"Program counter outside code: {pc}")
    try:
        first = read_byte(pc)
        if type(first) is not int or not 0 <= first <= 255:
            raise UVMError(f"Non-byte instruction memory at {pc}")
        opcode = first & ((1 << isa.opcode_bits) - 1)
        if opcode not in isa.by_opcode:
            raise UVMError(f"Unknown opcode {opcode} at {pc}")
        spec = isa.by_opcode[opcode]
        if pc + spec.size > end:
            raise UVMError(f"Truncated instruction at {pc}")
        raw = bytes(read_byte(i) for i in range(pc, pc + spec.size))
    except (TypeError, OverflowError, ValueError) as exc:
        if isinstance(exc, UVMError):
            raise
        raise UVMError(f"Invalid instruction bytes at {pc}") from exc
    word = int.from_bytes(raw, "little")
    shift = isa.opcode_bits
    args = []
    for field in spec.fields:
        bits = word >> shift & ((1 << field.bits) - 1)
        args.append(field.from_bits(bits))
        shift += field.bits
    if word >> shift:
        raise UVMError(f"Nonzero reserved bits at {pc}")
    return Instruction(spec, tuple(args)), pc + spec.size

def disassemble(data, isa):
    program, pc = [], 0
    while pc < len(data):
        instruction, pc = decode_at(data.__getitem__, pc, len(data), isa)
        program.append(instruction)
    return program

def hex_bytes(data):
    return ", ".join(f"0x{byte:02X}" for byte in data)
