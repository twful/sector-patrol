"""Register UVM: 128 registers and unified memory."""
from uvm.machine import Machine
from task1.language import ISA1

class TaskMachine(Machine):
    def __init__(self, binary):
        super().__init__(binary, ISA1)
        self.regs = [0] * 128

    def execute(self, op, args):
        if op == "ldi":
            dest, constant = args
            self.regs[dest] = constant
        elif op == "ld":
            dest, address_reg = args
            self.regs[dest] = self.memory.read(self.regs[address_reg])
        elif op == "st":
            offset, address_reg, source = args
            self.memory.write(self.regs[address_reg] + offset, self.regs[source])
        else:
            super().execute(op, args)
