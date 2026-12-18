"""Interpreter for the one-address virtual machine (task 4)."""
from assembler import MEM_SIZE, OP_BY_CODE, NO_ARG_OPS


class MachineError(RuntimeError):
    pass


def read_number():
    try:
        return int(input("<- "))
    except (ValueError, EOFError) as exc:
        raise MachineError("Expected an integer input") from exc


def write_number(value):
    print("->", value)


class AccumulatorVM:
    def __init__(self, code, read=read_number, write=write_number, limit=1_000_000):
        if len(code) > MEM_SIZE or not all(type(word) is int for word in code):
            raise MachineError("Invalid program memory")
        self.mem = list(code) + [0] * (MEM_SIZE - len(code))
        self.acc = 0
        self.pc = 0
        self.read = read
        self.write = write
        self.limit = limit

    def execute(self):
        for _ in range(self.limit):
            if not 0 <= self.pc < MEM_SIZE:
                raise MachineError("Program counter outside memory")
            word = self.mem[self.pc]
            if type(word) is not int or word < 0:
                raise MachineError(f"Invalid instruction at {self.pc}: {word}")
            opcode, arg = divmod(word, 1000)
            op = OP_BY_CODE.get(opcode)
            if op is None or op == "const":
                raise MachineError(f"Invalid executable instruction at {self.pc}: {word}")
            if op in NO_ARG_OPS and arg != 0:
                raise MachineError(f"Invalid unused operand at {self.pc}")
            self.pc += 1
            if op == "halt":
                return self.acc
            if op == "get":
                self.acc = self.read()
            elif op == "put":
                self.write(self.acc)
            elif op == "ld":
                self.acc = self.mem[arg]
            elif op == "st":
                self.mem[arg] = self.acc
            elif op == "add":
                self.acc += self.mem[arg]
            elif op == "sub":
                self.acc -= self.mem[arg]
            elif op == "j":
                self.pc = arg
            elif op == "jz" and self.acc == 0:
                self.pc = arg
            elif op == "jpos" and self.acc > 0:
                self.pc = arg
        raise MachineError("Instruction limit exceeded (possible infinite loop)")
