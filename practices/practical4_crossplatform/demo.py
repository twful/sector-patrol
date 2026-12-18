"""Run practical work 4 task 1-9 from the terminal."""
import argparse
from pathlib import Path
from assembler import pass1, pass2, encode, assemble
from accumulator_vm import AccumulatorVM, MachineError
from stack_vm import StackVM
import stack_vm
import register_vm
from binary_code import save_code, load_code

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "examples/sum.asm"
DEFAULT_INPUT = list(range(1, 10)) + [0]


def scripted_reader(values):
    values = iter(values)

    def read():
        try:
            value = next(values)
        except StopIteration as exc:
            raise MachineError("Input ended before zero") from exc
        print("<-", value)
        return value

    return read


def run_task(number, source=SOURCE, automated=False):
    if number <= 4:
        text = Path(source).read_text(encoding="utf-8-sig")
        symbols, symbolic = pass1(text)
        if number == 1:
            print("Symbol table:", symbols)
            print("Symbolic intermediate code:")
            for word in symbolic:
                print(word)
        elif number == 2:
            for index, word in enumerate(pass2(symbols, symbolic)):
                print(f"{index}: {word}")
        elif number == 3:
            print(encode(pass2(symbols, symbolic)))
        elif automated:
            AccumulatorVM(assemble(text), read=scripted_reader(DEFAULT_INPUT)).execute()
        else:
            AccumulatorVM(assemble(text)).execute()
    elif number == 5:
        print("Stack VM: a = 1, b = -3, c = 2")
        StackVM(stack_vm.discriminant()).execute()
    elif number == 6:
        if automated:
            StackVM(stack_vm.SUM_PROGRAM, read=scripted_reader(DEFAULT_INPUT)).execute()
        else:
            StackVM(stack_vm.SUM_PROGRAM).execute()
    elif number == 7:
        print("Register VM: a = 1, b = -3, c = 2")
        register_vm.RegisterVM(register_vm.discriminant()).execute()
    elif number == 8:
        if automated:
            register_vm.RegisterVM(register_vm.SUM_PROGRAM, read=scripted_reader(DEFAULT_INPUT)).execute()
        else:
            register_vm.RegisterVM(register_vm.SUM_PROGRAM).execute()
    elif number == 9:
        build = ROOT / "build"
        build.mkdir(exist_ok=True)
        path = build / "stack_sum.svm"
        data = save_code(path, stack_vm.SUM_PROGRAM)
        restored = load_code(path)
        assert restored == stack_vm.SUM_PROGRAM
        print("Saved:", path)
        print("Bytes:", len(data))
        print(data.hex(" "))
        print("Restored:", restored)
        StackVM(restored, read=scripted_reader(DEFAULT_INPUT)).execute()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=int, choices=range(1, 10))
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--demo", action="store_true", help="Use scripted input 1..9, 0")
    args = parser.parse_args()
    try:
        run_task(args.task, args.source, args.demo)
    except (ValueError, RuntimeError, OSError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
