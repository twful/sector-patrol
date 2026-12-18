"""Stack UVM with direct memory reads and stack-addressed writes."""
from uvm.machine import Machine
from uvm.model import UVMError
from task2.language import ISA2

class TaskMachine(Machine):
    def __init__(self, binary):
        super().__init__(binary, ISA2)
        self.stack = []

    def pop(self):
        if not self.stack:
            raise UVMError("Stack underflow")
        return self.stack.pop()

    def execute(self, op, args):
        if op == "push":
            self.stack.append(args[0])
        elif op == "ld":
            self.stack.append(self.memory.read(args[0]))
        elif op == "st":
            value = self.pop()
            address = self.pop()
            self.memory.write(address, value)
        else:
            super().execute(op, args)
