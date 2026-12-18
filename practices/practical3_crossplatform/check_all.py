"""One-command check of all 14 exercises. Does not open any windows."""
import argparse
import contextlib
import datetime
import io
import os
from pathlib import Path
import subprocess
import sys
import lisp
import mini1c

ROOT = Path(__file__).resolve().parent
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--brief", action="store_true", help="Only show PASS lines")
OPTIONS = parser.parse_args()


def cli(program, *args, input_text=None):
    process = subprocess.run([sys.executable, "-X", "utf8", program, *args],
                             input=input_text, cwd=ROOT, env=ENV,
                             capture_output=True, encoding="utf-8", timeout=30)
    assert process.returncode == 0, process.stderr or process.stdout
    return process.stdout


def lisp_example(file, *options):
    return cli("lisp.py", *options, "examples/lisp/" + file)


def mini_example(file):
    return cli("mini1c.py", "examples/mini1c/" + file)


def report(number, name, text=""):
    print(f"PASS {number:02d}: {name}")
    if text and not OPTIONS.brief:
        print(text.rstrip("\n"))
    print()


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


# 1. REPL: multiline expression, persistent state and error recovery.
out = cli("lisp.py", input_text="(+ 2 3)\n(define x 7)\n(* x\n 6)\nmissing\n(+ x 1)\n:quit\n")
assert "lisp> 5" in out and "42" in out and "Error:" in out and "lisp> 8" in out, out
report(1, "Lisp REPL", out)

# 2. Number/ASCII characters.
out = lisp_example("task02_output.lsp")
assert out == "42\nABCDEF\n", out
report(2, "Number and ASCII output", out)

# 3. Lazy if and recursive factorial.
out = lisp_example("task03_factorial_recursive.lsp")
assert "factorial(0) = 1" in out and "factorial(5) = 120" in out and "3628800" in out
assert lisp.run("(if #t 42 (/ 1 0))") == 42
report(3, "If and recursive factorial", out)

# 4. Counted for and reverse step.
out = lisp_example("task04_factorial_loop.lsp")
assert "factorial(0) = 1" in out and "factorial(5) = 120" in out and "3628800" in out
assert lisp.run("(define s 0) (for (i 4 0 -1) (set! s (+ s i))) s") == 10
report(4, "Counted loop and iterative factorial", out)

# 5. Real Lisp drawing calls using headless graphics backend.
graphics = lisp.Graphics(headless=True)
env = lisp.standard_env(graphics)
capture = io.StringIO()
with contextlib.redirect_stdout(capture):
    lisp.run(read("examples/lisp/task05_sky.lsp"), env)
out = capture.getvalue()
assert "rnd first = 270369" in out
assert graphics.width == 800 and graphics.height == 520 and len(graphics.shapes) == 210
assert all(shape[0] == "circle" and 0 <= shape[1] < 800 and 0 <= shape[2] < 520
           for shape in graphics.shapes)
assert lisp.run("(set! state 1) (array (rnd) (rnd) (rnd) (rnd) (rnd))", env) == [
    270369, 67634689, 2647435461, 307599695, 2398689233]
report(5, "Lisp xorshift32 and starry sky (headless)", out)

# 6. Strings, comments and configuration.
out = lisp_example("task06_config.lsp")
assert "[display]" in out and "width=800" in out and "Missing key: default" in out
assert lisp.run('; comment\n"hello; world"') == "hello; world"
assert lisp.run('"escaped \\"quote\\""') == 'escaped "quote"'
report(6, "INI-like configuration, comments and strings", out)

# 7. Higher-order functions and arrays.
out = lisp_example("task07_arrays.lsp")
assert "Map squares: (1 4 9 16 25 36)" in out and "Filter even: (2 4 6)" in out
assert "After update: (10 2 3 4 5 6)" in out
assert lisp.run("(filter (lambda (x) #f) (array 1 2))") == []
report(7, "Arrays, map and filter", out)

# 8. ASCII Mandelbrot: validate exact size and nonempty symmetric image.
out = lisp_example("task08_mandelbrot.lsp")
rows = out.splitlines()
assert len(rows) == 28 and all(len(row) == 78 for row in rows)
assert "@" in out and rows == rows[::-1]
report(8, "Mandelbrot fractal (78x28)", out)

# 9. Case sensitivity for identifiers and keywords, strings unchanged.
out = mini_example("task09_case.1c")
assert out.splitlines()[0] == "15" and "Регистр сохраняется." in out
scope = mini1c.run("пЕрЕм X; x = 7; еСлИ X = 7 ТоГдА y = 9; КОНЕЦЕСЛИ;")
assert scope.get("Y") == 9
report(9, "Case-insensitive Mini-1C", out)

# 10. ISO weekday for known Monday and weekend dates.
out = mini_example("task10_date.1c")
assert "Проверка: 19.12.2026 = 6" in out
assert mini1c.day_of_week(datetime.date(2026, 12, 14)) == 1
assert mini1c.day_of_week(datetime.date(2026, 12, 20)) == 7
report(10, "Current date and day of week", out)

# 11. Test all three branches of the exact example, independent of today.
source = read("examples/mini1c/task11_if.1c")
for day, expected in [(18, "Сегодня рабочий день."), (19, "Сегодня суббота."), (20, "Сегодня воскресенье.")]:
    capture = io.StringIO()
    now = lambda day=day: datetime.datetime(2026, 12, day, 12)
    with contextlib.redirect_stdout(capture):
        mini1c.run(source, mini1c.standard_scope(now))
    assert capture.getvalue().strip() == expected
out = mini_example("task11_if.1c")
report(11, "If / ElseIf / Else (all three branches tested)", out)

# 12. Recursive functions.
out = mini_example("task12_factorial.1c")
assert "Факториал(0) = 1" in out and "Факториал(5) = 120" in out and "3628800" in out
scope = mini1c.run("Ответ = Ф(6); Функция Ф(А) Если А <= 1 Тогда Возврат 1; КонецЕсли; Возврат А * Ф(А-1); КонецФункции;")
assert scope.get("ответ") == 720
report(12, "Mini-1C functions and factorial", out)

# 13. Inclusive For, While, continue and break.
out = mini_example("task13_loops.1c")
assert "Цикл Для:\n1\n2\n3\n4\n5" in out
assert "Цикл Пока:\n3\n2\n1" in out and "Факториал без рекурсии = 120" in out
scope = mini1c.run("С = 0; Для И = 1 По 9 Цикл Если И = 2 Тогда Продолжить; КонецЕсли; Если И = 5 Тогда Прервать; КонецЕсли; С = С + И; КонецЦикла;")
assert scope.get("с") == 8
report(13, "Mini-1C counted and conditional loops", out)

# 14. Arrays and all operations.
out = mini_example("task14_arrays.1c")
assert "После изменения: [5, 10, 25]" in out and "Сумма: 40" in out and "После очистки: 0" in out
scope = mini1c.run("А = Новый Массив(2); А.Установить(0, 3); А[1] = 4;")
assert scope.get("а") == [3, 4]
report(14, "Mini-1C arrays, indexing, foreach", out)

print("ALL 14 LOGIC CHECKS PASSED. Tkinter window: run task 5 separately.")
