"""Accumulator UVM with address-plus-offset loads."""
from uvm.machine import Machine
from task3.language import ISA3

class TaskMachine(Machine):
    def __init__(self, binary):
        super().__init__(binary, ISA3)
        self.acc = 0

    def execute(self, op, args):
        if op == "ldi":
            self.acc = args[0]
        elif op == "ld":
            self.acc = self.memory.read(self.acc + args[0])
        elif op == "st":
            self.memory.write(args[0], self.acc)
        else:
            super().execute(op, args)
