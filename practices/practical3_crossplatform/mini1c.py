"""Educational interpreter of a small, case-insensitive subset of 1C."""
import argparse
import datetime as dt
import re
import sys
from dataclasses import dataclass
from pathlib import Path


class MiniError(Exception):
    pass


@dataclass
class Token:
    kind: str
    value: object
    line: int
    col: int


TOKEN = re.compile(
    r'(?P<space>\s+)|(?P<comment>//[^\n]*)|'
    r'(?P<string>"(?:[^"\r\n]|"")*")|'
    r'(?P<number>\d+(?:\.\d+)?)|'
    r'(?P<id>[^\W\d]\w*)|'
    r'(?P<op><=|>=|<>|!=|[+*/%<>=(),;.\[\]-])',
    re.UNICODE,
)


def lex(source):
    tokens = []
    pos, line, col = 0, 1, 1
    while pos < len(source):
        match = TOKEN.match(source, pos)
        if not match:
            raise MiniError(f"Строка {line}, столбец {col}: неожиданный символ {source[pos]!r}")
        kind = match.lastgroup
        text = match.group()
        if kind == "id":
            tokens.append(Token(kind, text.casefold(), line, col))
        elif kind == "number":
            tokens.append(Token(kind, float(text) if "." in text else int(text), line, col))
        elif kind == "string":
            tokens.append(Token(kind, text[1:-1].replace('""', '"'), line, col))
        elif kind == "op":
            tokens.append(Token(kind, text, line, col))
        if "\n" in text:
            line += text.count("\n")
            col = len(text.rsplit("\n", 1)[-1]) + 1
        else:
            col += len(text)
        pos = match.end()
    tokens.append(Token("eof", None, line, col))
    return tokens


# AST nodes are tuples: (kind, operands...). Nothing is executed by Python eval().
class Parser:
    def __init__(self, source):
        self.tokens = lex(source)
        self.pos = 0

    @property
    def current(self):
        return self.tokens[self.pos]

    def error(self, message):
        t = self.current
        return MiniError(f"Строка {t.line}, столбец {t.col}: {message}")

    def check(self, text):
        t = self.current
        return t.kind in ("id", "op") and t.value == text.casefold()

    def accept(self, text):
        if self.check(text):
            self.pos += 1
            return True
        return False

    def expect(self, text):
        if not self.accept(text):
            raise self.error(f"ожидалось {text!r}")

    def identifier(self):
        if self.current.kind != "id":
            raise self.error("ожидался идентификатор")
        value = self.current.value
        self.pos += 1
        return value

    def parse(self):
        result = self.block()
        if self.current.kind != "eof":
            raise self.error("лишний текст")
        return result

    def block(self, stops=()):
        body = []
        while self.current.kind != "eof" and not any(self.check(k) for k in stops):
            if self.accept(";"):
                continue
            body.append(self.statement())
        return body

    def finish(self):
        if self.accept(";"):
            return
        if self.current.kind == "eof":
            return
        raise self.error("ожидалась ';'")

    def statement(self):
        # If and each ElseIf own a condition and statement list. Only selected
        # branch is evaluated at runtime, not while building the AST.
        if self.accept("если"):
            condition = self.expression()
            self.expect("тогда")
            branches = [(condition, self.block(("иначеесли", "иначе", "конецесли")))]
            while self.accept("иначеесли"):
                condition = self.expression()
                self.expect("тогда")
                branches.append((condition, self.block(("иначеесли", "иначе", "конецесли"))))
            other = self.block(("конецесли",)) if self.accept("иначе") else []
            self.expect("конецесли")
            self.accept(";")
            return ("if", branches, other)
        if self.accept("функция"):
            name = self.identifier()
            self.expect("(")
            params = []
            if not self.check(")"):
                params.append(self.identifier())
                while self.accept(","):
                    params.append(self.identifier())
            self.expect(")")
            if len(set(params)) != len(params):
                raise self.error("повтор параметра")
            self.accept("экспорт")
            body = self.block(("конецфункции",))
            self.expect("конецфункции")
            self.accept(";")
            return ("function", name, params, body)
        if self.accept("возврат"):
            value = ("literal", None) if self.check(";") else self.expression()
            self.finish()
            return ("return", value)
        if self.accept("для"):
            if self.accept("каждого"):
                name = self.identifier()
                self.expect("из")
                iterable = self.expression()
                self.expect("цикл")
                body = self.block(("конеццикла",))
                self.expect("конеццикла")
                self.accept(";")
                return ("foreach", name, iterable, body)
            name = self.identifier()
            self.expect("=")
            start = self.expression()
            self.expect("по")
            stop = self.expression()
            self.expect("цикл")
            body = self.block(("конеццикла",))
            self.expect("конеццикла")
            self.accept(";")
            return ("for", name, start, stop, body)
        if self.accept("пока"):
            condition = self.expression()
            self.expect("цикл")
            body = self.block(("конеццикла",))
            self.expect("конеццикла")
            self.accept(";")
            return ("while", condition, body)
        if self.accept("прервать"):
            self.finish()
            return ("break",)
        if self.accept("продолжить"):
            self.finish()
            return ("continue",)
        if self.accept("перем"):
            names = [self.identifier()]
            while self.accept(","):
                names.append(self.identifier())
            self.finish()
            return ("declare", names)

        # Assignment and equality both use '=' in 1C. A leading writable
        # expression followed by '=' is parsed as an assignment statement.
        saved = self.pos
        if self.current.kind == "id":
            target = self.postfix()
            if self.accept("="):
                if target[0] not in ("var", "index"):
                    raise self.error("недопустимая левая часть присваивания")
                value = self.expression()
                self.finish()
                return ("assign", target, value)
            self.pos = saved
        value = self.expression()
        self.finish()
        return ("expr", value)

    def expression(self):
        return self.binary(self.and_expr, ("или",))

    def and_expr(self):
        return self.binary(self.not_expr, ("и",))

    def not_expr(self):
        if self.accept("не"):
            return ("unary", "не", self.not_expr())
        return self.compare()

    def compare(self):
        return self.binary(self.add, ("=", "<>", "!=", "<", ">", "<=", ">="))

    def add(self):
        return self.binary(self.multiply, ("+", "-"))

    def multiply(self):
        return self.binary(self.unary, ("*", "/", "%"))

    def binary(self, next_level, operators):
        left = next_level()
        while any(self.check(op) for op in operators):
            op = self.current.value
            self.pos += 1
            left = ("binary", op, left, next_level())
        return left

    def unary(self):
        if self.accept("-"):
            return ("unary", "-", self.unary())
        if self.accept("+"):
            return ("unary", "+", self.unary())
        return self.postfix()

    def arguments(self):
        args = []
        if not self.check(")"):
            args.append(self.expression())
            while self.accept(","):
                args.append(self.expression())
        self.expect(")")
        return args

    def postfix(self):
        value = self.primary()
        while True:
            if self.accept("("):
                value = ("call", value, self.arguments())
            elif self.accept("["):
                index = self.expression()
                self.expect("]")
                value = ("index", value, index)
            elif self.accept("."):
                method = self.identifier()
                self.expect("(")
                value = ("method", value, method, self.arguments())
            else:
                return value

    def primary(self):
        token = self.current
        if token.kind in ("number", "string"):
            self.pos += 1
            return ("literal", token.value)
        if self.accept("истина"):
            return ("literal", True)
        if self.accept("ложь"):
            return ("literal", False)
        if self.accept("неопределено"):
            return ("literal", None)
        if self.accept("новый"):
            self.expect("массив")
            return ("new_array", self.arguments() if self.accept("(") else [])
        if self.accept("("):
            value = self.expression()
            self.expect(")")
            return value
        if self.current.kind == "id":
            return ("var", self.identifier())
        raise self.error("ожидалось выражение")


class Scope:
    def __init__(self, parent=None):
        self.data = {}
        self.parent = parent

    def get(self, name):
        key = name.casefold()
        if key in self.data:
            return self.data[key]
        if self.parent is not None:
            return self.parent.get(key)
        raise MiniError(f"Неизвестный идентификатор: {name}")

    def set(self, name, value):
        self.data[name.casefold()] = value


class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class BreakSignal(Exception):
    pass


class ContinueSignal(Exception):
    pass


@dataclass
class UserFunction:
    params: list
    body: list
    closure: Scope

    def __call__(self, *values):
        if len(values) != len(self.params):
            raise MiniError(f"Ожидалось аргументов: {len(self.params)}")
        local = Scope(self.closure)
        for name, value in zip(self.params, values):
            local.set(name, value)
        try:
            execute_block(self.body, local)
        except ReturnSignal as sig:
            return sig.value
        except (BreakSignal, ContinueSignal) as exc:
            raise MiniError("Управление циклом вне цикла") from exc
        return None


def value_string(value):
    if value is None:
        return "Неопределено"
    if isinstance(value, bool):
        return "Истина" if value else "Ложь"
    if isinstance(value, dt.datetime):
        return value.strftime("%d.%m.%Y %H:%M:%S")
    if isinstance(value, list):
        return "[" + ", ".join(value_string(v) for v in value) + "]"
    return str(value)


def integer(value, description="Индекс"):
    if type(value) is not int:
        raise MiniError(f"{description} должен быть целым числом")
    return value


def array_index(arr, index, allow_end=False):
    if not isinstance(arr, list):
        raise MiniError("Ожидался массив")
    index = integer(index)
    if index < 0 or index >= len(arr) + int(allow_end):
        raise MiniError("Индекс за границами массива")
    return index


def new_array(*sizes):
    if not sizes:
        return []
    if len(sizes) != 1:
        raise MiniError("Поддерживается одномерный массив")
    count = integer(sizes[0], "Размер массива")
    if not 0 <= count <= 1000000:
        raise MiniError("Недопустимый размер массива")
    return [None] * count


def day_of_week(value):
    if not isinstance(value, (dt.date, dt.datetime)):
        raise MiniError("ДеньНедели ожидает дату")
    return value.isoweekday()


def standard_scope(now=None):
    scope = Scope()
    scope.data.update({
        "сообщить": lambda *values: print(*(value_string(v) for v in values)),
        "текущаядата": now or dt.datetime.now,
        "деньнедели": day_of_week,
        "дата": dt.datetime,
    })
    return scope


def array_method(arr, name, args):
    if not isinstance(arr, list):
        raise MiniError("Метод доступен только для массива")
    if name == "добавить" and len(args) == 1:
        arr.append(args[0])
    elif name == "количество" and not args:
        return len(arr)
    elif name == "вставить" and len(args) == 2:
        arr.insert(array_index(arr, args[0], True), args[1])
    elif name == "удалить" and len(args) == 1:
        del arr[array_index(arr, args[0])]
    elif name == "очистить" and not args:
        arr.clear()
    elif name == "получить" and len(args) == 1:
        return arr[array_index(arr, args[0])]
    elif name == "установить" and len(args) == 2:
        arr[array_index(arr, args[0])] = args[1]
    else:
        raise MiniError(f"Неизвестный метод массива или неверные аргументы: {name}")
    return None


def evaluate(node, scope):
    kind, *args = node
    if kind == "literal":
        return args[0]
    if kind == "var":
        return scope.get(args[0])
    if kind == "unary":
        op, operand = args
        value = evaluate(operand, scope)
        if op == "не":
            return not bool(value)
        return -value if op == "-" else +value
    if kind == "binary":
        op, left, right = args
        a = evaluate(left, scope)
        if op == "и":
            return bool(a) and bool(evaluate(right, scope))
        if op == "или":
            return bool(a) or bool(evaluate(right, scope))
        b = evaluate(right, scope)
        if op == "+": return a + b
        if op == "-": return a - b
        if op == "*": return a * b
        if op == "/": return a / b
        if op == "%": return a % b
        if op == "=": return a == b
        if op in ("<>", "!="): return a != b
        if op == "<": return a < b
        if op == ">": return a > b
        if op == "<=": return a <= b
        if op == ">=": return a >= b
    if kind == "call":
        function = evaluate(args[0], scope)
        if not callable(function):
            raise MiniError("Попытка вызвать значение как функцию")
        return function(*(evaluate(arg, scope) for arg in args[1]))
    if kind == "new_array":
        return new_array(*(evaluate(arg, scope) for arg in args[0]))
    if kind == "index":
        arr = evaluate(args[0], scope)
        return arr[array_index(arr, evaluate(args[1], scope))]
    if kind == "method":
        arr = evaluate(args[0], scope)
        return array_method(arr, args[1], [evaluate(a, scope) for a in args[2]])
    raise MiniError(f"Неизвестное выражение: {kind}")


def assign(target, value, scope):
    if target[0] == "var":
        scope.set(target[1], value)
    elif target[0] == "index":
        arr = evaluate(target[1], scope)
        arr[array_index(arr, evaluate(target[2], scope))] = value


def loop_body(body, scope):
    try:
        execute_block(body, scope)
    except BreakSignal:
        return False
    except ContinueSignal:
        pass
    return True


def execute_block(body, scope):
    # Register functions before execution, so they can be called from earlier
    # statements and can call themselves or other functions recursively.
    for node in body:
        if node[0] == "function":
            _, name, params, statements = node
            scope.set(name, UserFunction(params, statements, scope))
    for node in body:
        kind, *args = node
        if kind == "function":
            continue
        if kind == "declare":
            for name in args[0]:
                scope.set(name, None)
        elif kind == "assign":
            assign(args[0], evaluate(args[1], scope), scope)
        elif kind == "expr":
            evaluate(args[0], scope)
        elif kind == "if":
            branches, other = args
            for condition, statements in branches:
                if bool(evaluate(condition, scope)):
                    execute_block(statements, scope)
                    break
            else:
                execute_block(other, scope)
        elif kind == "return":
            raise ReturnSignal(evaluate(args[0], scope))
        elif kind == "break":
            raise BreakSignal()
        elif kind == "continue":
            raise ContinueSignal()
        elif kind == "for":
            name, start, stop, statements = args
            first = integer(evaluate(start, scope), "Начало цикла")
            last = integer(evaluate(stop, scope), "Конец цикла")
            for i in range(first, last + 1):
                scope.set(name, i)
                if not loop_body(statements, scope):
                    break
        elif kind == "foreach":
            name, expr, statements = args
            arr = evaluate(expr, scope)
            if not isinstance(arr, list):
                raise MiniError("Для Каждого ожидает массив")
            for value in list(arr):
                scope.set(name, value)
                if not loop_body(statements, scope):
                    break
        elif kind == "while":
            condition, statements = args
            while bool(evaluate(condition, scope)):
                if not loop_body(statements, scope):
                    break
        else:
            raise MiniError(f"Неизвестная инструкция: {kind}")


def run(source, scope=None):
    if scope is None:
        scope = standard_scope()
    try:
        execute_block(Parser(source).parse(), scope)
    except (ReturnSignal, BreakSignal, ContinueSignal) as exc:
        raise MiniError("Возврат или управление циклом вне допустимого блока") from exc
    except (TypeError, ValueError, IndexError, ZeroDivisionError, RecursionError, OverflowError) as exc:
        raise MiniError(str(exc)) from exc
    return scope


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", help="Mini-1C source files")
    options = parser.parse_args()
    try:
        for path in options.files:
            run(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, MiniError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
