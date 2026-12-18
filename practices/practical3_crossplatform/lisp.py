"""Small educational Scheme-like interpreter for practical work 3."""
import argparse
import functools
import math
import operator
import sys
from pathlib import Path


class LispError(Exception):
    pass


class IncompleteInput(LispError):
    pass


class Symbol(str):
    """Distinguish an identifier from a string literal."""


def tokenize(source):
    tokens = []
    i = 0
    while i < len(source):
        c = source[i]
        if c.isspace():
            i += 1
        elif c == ";":
            while i < len(source) and source[i] != "\n":
                i += 1
        elif c in "()'":
            tokens.append(c)
            i += 1
        elif c == '"':
            i += 1
            chars = []
            while i < len(source) and source[i] != '"':
                if source[i] == "\\":
                    i += 1
                    if i == len(source):
                        raise IncompleteInput("Unfinished string escape")
                    chars.append({"n": "\n", "r": "\r", "t": "\t", '"': '"', "\\": "\\"}.get(source[i], source[i]))
                else:
                    chars.append(source[i])
                i += 1
            if i == len(source):
                raise IncompleteInput("Unclosed string")
            i += 1
            tokens.append(("string", "".join(chars)))
        else:
            start = i
            while i < len(source) and not source[i].isspace() and source[i] not in "()'\";":
                i += 1
            tokens.append(source[start:i])
    return tokens


def atom(token):
    if isinstance(token, tuple):
        return token[1]
    if token == "#t":
        return True
    if token == "#f":
        return False
    if token.lower().startswith("#x"):
        try:
            return int(token[2:], 16)
        except ValueError as exc:
            raise LispError("Invalid hexadecimal literal") from exc
    try:
        return int(token)
    except ValueError:
        pass
    try:
        return float(token)
    except ValueError:
        return Symbol(token)


def parse(source):
    tokens = tokenize(source)
    at = 0

    def expression():
        nonlocal at
        if at >= len(tokens):
            raise IncompleteInput("Expected expression")
        token = tokens[at]
        at += 1
        if token == "(":
            result = []
            while True:
                if at >= len(tokens):
                    raise IncompleteInput("Unclosed parenthesis")
                if tokens[at] == ")":
                    at += 1
                    return result
                result.append(expression())
        if token == ")":
            raise LispError("Unexpected closing parenthesis")
        if token == "'":
            return [Symbol("quote"), expression()]
        return atom(token)

    expressions = []
    while at < len(tokens):
        expressions.append(expression())
    return expressions


class Env(dict):
    def __init__(self, parent=None, **values):
        super().__init__(values)
        self.parent = parent

    def owner(self, name):
        if name in self:
            return self
        if self.parent is not None:
            return self.parent.owner(name)
        raise LispError(f"Unknown symbol: {name}")

    def lookup(self, name):
        return self.owner(name)[name]


class Procedure:
    def __init__(self, params, body, env):
        if not isinstance(params, list) or not all(isinstance(p, Symbol) for p in params):
            raise LispError("Procedure parameters must be identifiers")
        if len(set(params)) != len(params):
            raise LispError("Duplicate parameter")
        if not body:
            raise LispError("Empty procedure")
        self.params, self.body, self.env = params, body, env

    def __call__(self, *values):
        if len(values) != len(self.params):
            raise LispError(f"Expected {len(self.params)} arguments, got {len(values)}")
        local = Env(self.env)
        local.update(zip(self.params, values))
        return eval_body(self.body, local)


def truth(value):
    # Scheme: only #f is false. In particular, zero is true.
    return value is not False


def eval_body(body, env):
    result = None
    for expression in body:
        result = evaluate(expression, env)
    return result


def require_arity(args, minimum, maximum=None):
    if maximum is None:
        maximum = minimum
    if not minimum <= len(args) <= maximum:
        raise LispError(f"Wrong number of operands ({len(args)})")


def evaluate(expression, env):
    if isinstance(expression, Symbol):
        return env.lookup(expression)
    if not isinstance(expression, list):
        return expression
    if not expression:
        raise LispError("Cannot call an empty list")
    head, *args = expression
    name = str(head) if isinstance(head, Symbol) else None

    if name == "quote":
        require_arity(args, 1)
        return args[0]
    if name == "if":
        require_arity(args, 2, 3)
        if truth(evaluate(args[0], env)):
            return evaluate(args[1], env)
        return evaluate(args[2], env) if len(args) == 3 else None
    if name == "begin":
        return eval_body(args, env)
    if name == "define":
        if len(args) < 2:
            raise LispError("define needs a name and a value")
        target = args[0]
        if isinstance(target, list) and target and isinstance(target[0], Symbol):
            env[target[0]] = Procedure(target[1:], args[1:], env)
        elif isinstance(target, Symbol) and len(args) == 2:
            env[target] = evaluate(args[1], env)
        else:
            raise LispError("Invalid define")
        return None
    if name == "lambda":
        if len(args) < 2:
            raise LispError("lambda needs parameters and body")
        return Procedure(args[0], args[1:], env)
    if name == "set!":
        require_arity(args, 2)
        if not isinstance(args[0], Symbol):
            raise LispError("set! needs an identifier")
        value = evaluate(args[1], env)
        env.owner(args[0])[args[0]] = value
        return None
    if name == "let":
        if len(args) < 2 or not isinstance(args[0], list):
            raise LispError("let needs bindings and body")
        local = Env(env)
        for binding in args[0]:
            if not isinstance(binding, list) or len(binding) != 2 or not isinstance(binding[0], Symbol):
                raise LispError("Invalid let binding")
            local[binding[0]] = evaluate(binding[1], env)
        return eval_body(args[1:], local)
    if name == "for":
        # (for (i start stop [step]) body...). Stop is excluded, as with range().
        if len(args) < 2 or not isinstance(args[0], list) or len(args[0]) not in (3, 4):
            raise LispError("Use (for (i start stop [step]) body...)")
        var, *bounds = args[0]
        if not isinstance(var, Symbol):
            raise LispError("Invalid loop variable")
        values = [evaluate(b, env) for b in bounds]
        if not all(type(v) is int for v in values):
            raise LispError("Loop bounds must be integers")
        if len(values) == 3 and values[2] == 0:
            raise LispError("Loop step cannot be zero")
        local = Env(env)
        result = None
        for i in range(*values):
            local[var] = i
            result = eval_body(args[1:], local)
        return result
    if name == "while":
        if len(args) < 2:
            raise LispError("while needs condition and body")
        result = None
        while truth(evaluate(args[0], env)):
            result = eval_body(args[1:], env)
        return result
    if name == "and":
        result = True
        for arg in args:
            result = evaluate(arg, env)
            if not truth(result):
                return False
        return result
    if name == "or":
        for arg in args:
            result = evaluate(arg, env)
            if truth(result):
                return result
        return False
    procedure = evaluate(head, env)
    if not callable(procedure):
        raise LispError(f"Not a function: {format_value(procedure)}")
    values = [evaluate(arg, env) for arg in args]
    try:
        return procedure(*values)
    except LispError:
        raise
    except (TypeError, ValueError, IndexError, ZeroDivisionError, OverflowError) as exc:
        raise LispError(str(exc)) from exc


def format_value(value, quoted=False):
    if value is True:
        return "#t"
    if value is False:
        return "#f"
    if value is None:
        return ""
    if isinstance(value, Symbol):
        return str(value)
    if isinstance(value, str):
        if not quoted:
            return value
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(value, list):
        return "(" + " ".join(format_value(x, True) for x in value) + ")"
    if isinstance(value, Procedure):
        return "<procedure>"
    return str(value)


class Graphics:
    """Tk canvas interface; headless mode records the same drawing commands."""
    def __init__(self, headless=False):
        self.headless = headless
        self.root = None
        self.canvas = None
        self.width = self.height = 0
        self.background = ""
        self.shapes = []

    def window(self, width, height, title):
        if self.width:
            raise LispError("Only one window is supported")
        self.width, self.height = int(width), int(height)
        if not (1 <= self.width <= 4000 and 1 <= self.height <= 4000):
            raise LispError("Invalid window dimensions")
        if not self.headless:
            import tkinter as tk
            self.root = tk.Tk()
            self.root.title(str(title))
            self.root.resizable(False, False)
            self.canvas = tk.Canvas(self.root, width=self.width, height=self.height, highlightthickness=0)
            self.canvas.pack()

    def ensure(self):
        if not self.width:
            raise LispError("Create a window before drawing")

    def clear(self, color):
        self.ensure()
        self.shapes.clear()
        self.background = color
        if self.canvas:
            self.canvas.delete("all")
            self.canvas.configure(bg=color)

    def circle(self, x, y, radius, color):
        self.ensure()
        if radius < 0:
            raise LispError("Negative circle radius")
        self.shapes.append(("circle", x, y, radius, color))
        if self.canvas:
            self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill=color, outline="")

    def line(self, x1, y1, x2, y2, color):
        self.ensure()
        self.shapes.append(("line", x1, y1, x2, y2, color))
        if self.canvas:
            self.canvas.create_line(x1, y1, x2, y2, fill=color)

    def rectangle(self, x1, y1, x2, y2, color):
        self.ensure()
        self.shapes.append(("rectangle", x1, y1, x2, y2, color))
        if self.canvas:
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="")

    def show(self):
        self.ensure()
        if self.headless:
            print(f"Graphics: {self.width}x{self.height}; {len(self.shapes)} shapes")
        else:
            self.root.bind("<Escape>", lambda event: self.root.destroy())
            self.root.mainloop()


def subtract(first, *rest):
    return -first if not rest else functools.reduce(operator.sub, rest, first)


def divide(first, *rest):
    return 1 / first if not rest else functools.reduce(operator.truediv, rest, first)


def print_number(value):
    if type(value) not in (int, float):
        raise LispError("print-num expects a number")
    print(value, end="")


def print_char(value):
    if type(value) is not int or not 0 <= value <= 127:
        raise LispError("print-char expects ASCII code 0..127")
    print(chr(value), end="")


def checked_ref(values, index):
    if type(index) is not int or index < 0 or index >= len(values):
        raise LispError("Index outside array/string")
    return values[index]


def array_set(values, index, value):
    checked_ref(values, index)
    if not isinstance(values, list):
        raise LispError("array-set! expects an array")
    values[index] = value
    return None


def standard_env(graphics=None):
    graphics = graphics or Graphics()
    env = Env()
    env.update({
        "+": lambda *x: sum(x),
        "-": subtract,
        "*": lambda *x: math.prod(x),
        "/": divide,
        "mod": operator.mod, "quotient": operator.floordiv,
        "=": operator.eq, "!=": operator.ne, "<": operator.lt,
        "<=": operator.le, ">": operator.gt, ">=": operator.ge,
        "not": lambda x: not truth(x),
        "abs": abs, "floor": math.floor, "sqrt": math.sqrt,
        "bit-and": operator.and_, "bit-xor": operator.xor,
        "shift-left": operator.lshift, "shift-right": operator.rshift,
        "array": lambda *x: list(x), "vector": lambda *x: list(x),
        "len": len, "ref": checked_ref, "array-set!": array_set,
        "vector-length": len, "vector-ref": checked_ref, "vector-set!": array_set,
        "map": lambda fn, xs: [fn(x) for x in xs],
        "filter": lambda fn, xs: [x for x in xs if truth(fn(x))],
        "string-ref": checked_ref, "string=?": operator.eq,
        "string-append": lambda *x: "".join(x),
        "print-num": print_number, "print-char": print_char,
        "display": lambda x: print(format_value(x), end=""),
        "newline": lambda: print(),
        "print": lambda *x: print(*(format_value(v) for v in x)),
        "window": graphics.window, "clear": graphics.clear,
        "circle": graphics.circle, "line": graphics.line,
        "rectangle": graphics.rectangle, "show": graphics.show,
    })
    return env


def run(source, env=None):
    if env is None:
        env = standard_env()
    return eval_body(parse(source), env)


def repl(env):
    print("Mini Lisp REPL. :quit to exit.")
    pending = ""
    while True:
        try:
            line = input("... " if pending else "lisp> ")
            if not pending and line.strip() in (":quit", ":exit"):
                break
            pending += line + "\n"
            try:
                expressions = parse(pending)
            except IncompleteInput:
                continue
            pending = ""
            for expression in expressions:
                result = evaluate(expression, env)
                if result is not None:
                    print(format_value(result, True))
        except EOFError:
            print()
            if pending:
                print("Error: incomplete expression", file=sys.stderr)
            break
        except KeyboardInterrupt:
            print()
            pending = ""
        except (LispError, RecursionError) as exc:
            print(f"Error: {exc}")
            pending = ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="*", help="Lisp source files; no files starts REPL")
    parser.add_argument("--headless", action="store_true", help="Record graphics commands without opening Tk")
    options = parser.parse_args()
    env = standard_env(Graphics(options.headless))
    try:
        for path in options.files:
            run(Path(path).read_text(encoding="utf-8-sig"), env)
        if not options.files:
            repl(env)
    except (OSError, LispError, RecursionError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        # Tk raises TclError if no display is available.
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
