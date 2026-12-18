"""Stack-based virtual machine and programs (tasks 5 and 6)."""
from accumulator_vm import MachineError, read_number, write_number

STACK_OPS = {
    "push": 1, "pop": 0, "dup": 0, "add": 0, "sub": 0,
    "mul": 0, "div": 0, "get": 0, "put": 0,
    "load": 1, "store": 1, "j": 1, "jz": 1, "jpos": 1, "halt": 0,
}


def int_div(a, b):
    """Integer division, truncating towards zero, without float conversion."""
    if b == 0:
        raise MachineError("Division by zero")
    quotient = abs(a) // abs(b)
    return -quotient if (a < 0) != (b < 0) else quotient


def validate_code(code):
    for pc, instruction in enumerate(code):
        if not instruction:
            raise MachineError(f"Empty instruction at {pc}")
        op, *args = instruction
        if op not in STACK_OPS or len(args) != STACK_OPS[op]:
            raise MachineError(f"Invalid stack instruction at {pc}: {instruction!r}")
        if not all(type(a) is int for a in args):
            raise MachineError(f"Non-integer argument at {pc}")
        if op in ("load", "store") and not 0 <= args[0] < 16:
            raise MachineError(f"Memory address out of range at {pc}")
        if op in ("j", "jz", "jpos") and not 0 <= args[0] < len(code):
            raise MachineError(f"Jump address out of range at {pc}")


class StackVM:
    def __init__(self, code, read=read_number, write=write_number, limit=1_000_000):
        self.code = [tuple(i) for i in code]
        validate_code(self.code)
        self.stack = [0] * 16
        self.sp = 0
        self.mem = [0] * 16
        self.pc = 0
        self.read, self.write = read, write
        self.limit = limit

    def push(self, x):
        if self.sp >= len(self.stack):
            raise MachineError("Stack overflow")
        self.stack[self.sp] = x
        self.sp += 1

    def pop(self):
        if self.sp == 0:
            raise MachineError("Stack underflow")
        self.sp -= 1
        return self.stack[self.sp]

    def peek(self):
        if self.sp == 0:
            raise MachineError("Stack underflow")
        return self.stack[self.sp - 1]

    def execute(self):
        for _ in range(self.limit):
            if not 0 <= self.pc < len(self.code):
                raise MachineError("Stack VM fell off the program")
            op, *args = self.code[self.pc]
            self.pc += 1
            if op == "halt":
                return
            if op == "push":
                self.push(args[0])
            elif op == "pop":
                self.pop()
            elif op == "dup":
                self.push(self.peek())
            elif op in ("add", "sub", "mul", "div"):
                # Pop the right operand first; order matters for sub/div.
                b, a = self.pop(), self.pop()
                if op == "add":
                    value = a + b
                elif op == "sub":
                    value = a - b
                elif op == "mul":
                    value = a * b
                else:
                    value = int_div(a, b)
                self.push(value)
            elif op == "get":
                self.push(self.read())
            elif op == "put":
                self.write(self.pop())
            elif op == "load":
                self.push(self.mem[args[0]])
            elif op == "store":
                self.mem[args[0]] = self.pop()
            elif op == "j":
                self.pc = args[0]
            elif op == "jz":
                if self.pop() == 0:
                    self.pc = args[0]
            elif op == "jpos":
                if self.pop() > 0:
                    self.pc = args[0]
        raise MachineError("Instruction limit exceeded")


def discriminant(a=1, b=-3, c=2):
    # D = b*b - 4*a*c, all arithmetic is on the virtual stack.
    return [
        ("push", b), ("push", b), ("mul",),
        ("push", 4), ("push", a), ("mul",), ("push", c), ("mul",),
        ("sub",), ("put",), ("halt",),
    ]


SUM_PROGRAM = [
    ("push", 0),     # 0
    ("store", 0),    # 1: memory[0] is the sum
    ("get",),       # 2: loop
    ("dup",),       # 3: keep input for addition
    ("jz", 9),      # 4: if zero, finish (pops the duplicate)
    ("load", 0),    # 5
    ("add",),       # 6
    ("store", 0),   # 7
    ("j", 2),       # 8
    ("pop",),       # 9: discard original zero
    ("load", 0),    # 10
    ("put",),       # 11
    ("halt",),      # 12
]
