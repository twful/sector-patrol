"""Register-based virtual machine and programs (tasks 7 and 8)."""
from accumulator_vm import MachineError, read_number, write_number
from stack_vm import int_div

REG_OPS = {
    "move": 2, "mov": 2, "add": 3, "sub": 3, "mul": 3, "div": 3,
    "get": 1, "put": 1, "j": 1, "jz": 2, "jpos": 2, "halt": 0,
}


class RegisterVM:
    def __init__(self, code, read=read_number, write=write_number, limit=1_000_000):
        self.code = [tuple(i) for i in code]
        self.regs = [0] * 16
        self.pc = 0
        self.read, self.write = read, write
        self.limit = limit
        self.validate()

    def validate(self):
        for pc, instruction in enumerate(self.code):
            if not instruction:
                raise MachineError(f"Empty register instruction at {pc}")
            op, *args = instruction
            if op not in REG_OPS or len(args) != REG_OPS[op]:
                raise MachineError(f"Invalid instruction at {pc}: {instruction!r}")
            if not all(type(a) is int for a in args):
                raise MachineError(f"Non-integer operand at {pc}")
            if op in ("add", "sub", "mul", "div", "mov"):
                regs = args
            elif op in ("move", "get", "put", "jz", "jpos"):
                regs = args[:1]
            else:
                regs = []
            if not all(0 <= reg < len(self.regs) for reg in regs):
                raise MachineError(f"Register index out of range at {pc}")
            if op in ("j", "jz", "jpos") and not 0 <= args[-1] < len(self.code):
                raise MachineError(f"Jump target out of range at {pc}")

    def execute(self):
        r = self.regs
        for _ in range(self.limit):
            if not 0 <= self.pc < len(self.code):
                raise MachineError("Register VM fell off the program")
            op, *args = self.code[self.pc]
            self.pc += 1
            if op == "halt":
                return
            if op == "move":
                r[args[0]] = args[1]
            elif op == "mov":
                r[args[0]] = r[args[1]]
            elif op in ("add", "sub", "mul", "div"):
                rd, rs1, rs2 = args
                a, b = r[rs1], r[rs2]
                if op == "add":
                    r[rd] = a + b
                elif op == "sub":
                    r[rd] = a - b
                elif op == "mul":
                    r[rd] = a * b
                else:
                    r[rd] = int_div(a, b)
            elif op == "get":
                r[args[0]] = self.read()
            elif op == "put":
                self.write(r[args[0]])
            elif op == "j":
                self.pc = args[0]
            elif op == "jz" and r[args[0]] == 0:
                self.pc = args[1]
            elif op == "jpos" and r[args[0]] > 0:
                self.pc = args[1]
        raise MachineError("Instruction limit exceeded")


def discriminant(a=1, b=-3, c=2):
    return [
        ("move", 0, a), ("move", 1, b), ("move", 2, c),
        ("move", 3, 4), ("mul", 4, 1, 1), ("mul", 5, 3, 0),
        ("mul", 5, 5, 2), ("sub", 6, 4, 5), ("put", 6), ("halt",),
    ]


SUM_PROGRAM = [
    ("move", 0, 0),  # 0: accumulator register
    ("get", 1),      # 1: loop
    ("jz", 1, 5),    # 2: zero terminates
    ("add", 0, 0, 1),# 3
    ("j", 1),        # 4
    ("put", 0),      # 5
    ("halt",),       # 6
]
