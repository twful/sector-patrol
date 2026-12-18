"""Unified program/data memory and sequential fetch-decode-execute cycle."""
from uvm.model import UVMError
from uvm.codec import decode_at

MAX_ADDRESS = (1 << 31) - 1
MAX_DUMP_CELLS = 100_000

class Memory:
    """Sparse, zero-initialized memory; machine code bytes and data share cells."""
    def __init__(self, binary):
        if len(binary) > MAX_ADDRESS + 1:
            raise UVMError("Program is too large")
        self.cells = dict(enumerate(binary))

    @staticmethod
    def check_address(address):
        if type(address) is not int or not 0 <= address <= MAX_ADDRESS:
            raise UVMError(f"Invalid memory address: {address}")

    def read(self, address):
        self.check_address(address)
        return self.cells.get(address, 0)

    def write(self, address, value):
        self.check_address(address)
        if type(value) is not int:
            raise UVMError("Memory accepts integers only")
        self.cells[address] = value

    def dump(self, start, end):
        self.check_address(start)
        self.check_address(end)
        if start > end:
            raise UVMError("Dump start exceeds end")
        if end - start + 1 > MAX_DUMP_CELLS:
            raise UVMError(f"Dump range exceeds {MAX_DUMP_CELLS} cells")
        return [{"address": i, "value": self.read(i)} for i in range(start, end + 1)]

class Machine:
    def __init__(self, binary, isa):
        self.memory = Memory(binary)
        self.code_size = len(binary)
        self.isa = isa
        self.pc = 0
        self.executed = 0

    def run(self, trace=False):
        # The instruction sets have neither halt nor jump; stop at end of code.
        while self.pc < self.code_size:
            old_pc = self.pc
            instruction, self.pc = decode_at(self.memory.read, self.pc, self.code_size, self.isa)
            if trace:
                args = ", ".join(map(str, instruction.args))
                print(f"{old_pc:05d}: {instruction.spec.mnemonic} {args}".rstrip())
            self.execute(instruction.spec.mnemonic, instruction.args)
            self.executed += 1
        return self

    def execute(self, op, args):
        raise UVMError(f"Unsupported instruction: {op}")
