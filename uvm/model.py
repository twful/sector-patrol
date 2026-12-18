"""Instruction definitions and intermediate representation for the UVMs."""
from dataclasses import dataclass

class UVMError(ValueError):
    """Invalid source, machine code or machine operation."""

@dataclass(frozen=True)
class Field:
    name: str
    bits: int
    signed: bool = False

    def to_bits(self, value):
        if type(value) is not int:
            raise UVMError(f"{self.name}: expected an integer")
        lo = -(1 << (self.bits - 1)) if self.signed else 0
        hi = (1 << (self.bits - int(self.signed))) - 1
        if not lo <= value <= hi:
            raise UVMError(f"{self.name}: {value} outside [{lo}, {hi}]")
        return value & ((1 << self.bits) - 1)

    def from_bits(self, value):
        if self.signed and value & (1 << (self.bits - 1)):
            return value - (1 << self.bits)
        return value

@dataclass(frozen=True)
class Spec:
    mnemonic: str
    opcode: int
    size: int
    fields: tuple

@dataclass(frozen=True)
class Instruction:
    spec: Spec
    args: tuple

    def __post_init__(self):
        if len(self.args) != len(self.spec.fields):
            raise UVMError(f"{self.spec.mnemonic}: expected {len(self.spec.fields)} operands")
        for field, value in zip(self.spec.fields, self.args):
            field.to_bits(value)

    def field_values(self):
        # The specification's A, B, C, D are the unsigned encoded bit fields.
        return {"A": self.spec.opcode, **{
            chr(ord("B") + i): f.to_bits(value)
            for i, (f, value) in enumerate(zip(self.spec.fields, self.args))
        }}

class ISA:
    def __init__(self, opcode_bits, specs):
        self.opcode_bits = opcode_bits
        self.by_name = {s.mnemonic: s for s in specs}
        self.by_opcode = {s.opcode: s for s in specs}
        assert len(self.by_name) == len(self.by_opcode) == len(specs)
        for s in specs:
            assert 0 <= s.opcode < 1 << opcode_bits
            assert opcode_bits + sum(f.bits for f in s.fields) <= 8 * s.size

    def instruction(self, mnemonic, args):
        if not isinstance(mnemonic, str) or mnemonic.lower() not in self.by_name:
            raise UVMError(f"Unknown mnemonic: {mnemonic!r}")
        return Instruction(self.by_name[mnemonic.lower()], tuple(args))

def parse_int(token, allow_register=False):
    token = token.strip()
    if allow_register and token.lower().startswith("r"):
        token = token[1:]
    try:
        # Decimal (including leading zeros), with optional 0x/0b/0o prefix.
        return int(token, 0) if token.lower().lstrip("+-").startswith(("0x", "0b", "0o")) else int(token, 10)
    except ValueError as exc:
        raise UVMError(f"Invalid integer: {token!r}") from exc
