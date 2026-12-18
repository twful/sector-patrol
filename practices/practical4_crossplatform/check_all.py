"""Run practical work 4 demonstrations and check expected results."""
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil
import subprocess
import sys
import assembler
from accumulator_vm import AccumulatorVM, MachineError
import stack_vm
import register_vm
from binary_code import save_code, load_code
from demo import run_task, SOURCE, DEFAULT_INPUT, ROOT

EXPECTED_CODE = [3010, 4011, 1000, 8007, 5011, 4011, 9002, 3011, 2000, 10000, 0, 0]
EXPECTED_SYMBOLIC = [
    ('ld', 'zero'), ('st', 'sum'), ('get', 0), ('jz', 'done'),
    ('add', 'sum'), ('st', 'sum'), ('j', 'loop'), ('ld', 'sum'),
    ('put', 0), ('halt', 0), ('const', 0), ('const', 0)
]
EXPECTED_RESOLVED = [
    ('ld', 10), ('st', 11), ('get', 0), ('jz', 7), ('add', 11),
    ('st', 11), ('j', 2), ('ld', 11), ('put', 0), ('halt', 0),
    ('const', 0), ('const', 0)
]

def result(cls, code, inputs=()):
    values = iter(inputs)
    output = []
    cls(code, read=lambda: next(values), write=output.append).execute()
    return output

def fails(action, exc):
    try:
        action()
    except exc:
        return
    raise AssertionError("Expected " + exc.__name__)

def test_python():
    text = SOURCE.read_text(encoding="utf-8-sig")
    symbols, symbolic = assembler.pass1(text)
    assert symbols == {'loop': 2, 'done': 7, 'zero': 10, 'sum': 11}
    assert symbolic == EXPECTED_SYMBOLIC
    resolved = assembler.pass2(symbols, symbolic)
    assert resolved == EXPECTED_RESOLVED
    code = assembler.encode(resolved)
    assert code == EXPECTED_CODE
    for vm, program in [(AccumulatorVM, code),
                        (stack_vm.StackVM, stack_vm.SUM_PROGRAM),
                        (register_vm.RegisterVM, register_vm.SUM_PROGRAM)]:
        for inputs in [DEFAULT_INPUT, [0], [-4, 8, -2, 0], [1000, 999, 0]]:
            assert result(vm, program, inputs) == [sum(inputs)]
    for vm, program in [(stack_vm.StackVM, stack_vm.discriminant),
                        (register_vm.RegisterVM, register_vm.discriminant)]:
        for a,b,c in [(1,-3,2), (1,0,1), (2,4,2), (-2,7,5)]:
            assert result(vm, program(a,b,c)) == [b*b-4*a*c]
    fails(lambda: assembler.assemble("j missing"), assembler.AssemblyError)
    fails(lambda: assembler.assemble("l: halt\nl: const 0"), assembler.AssemblyError)
    fails(lambda: stack_vm.StackVM([("pop",),("halt",)]).execute(), MachineError)
    with TemporaryDirectory() as tmp:
        f=Path(tmp)/"test.svm"
        save_code(f, stack_vm.SUM_PROGRAM)
        assert load_code(f) == stack_vm.SUM_PROGRAM
        assert result(stack_vm.StackVM, load_code(f), DEFAULT_INPUT) == [45]
        f.write_bytes(f.read_bytes()[:-1])
        fails(lambda: load_code(f), MachineError)
    assert load_code(ROOT/"examples/stack_sum.svm") == stack_vm.SUM_PROGRAM

def main():
    test_python()
    for task in range(1, 10):
        print(f"\n=== Task {task} ===", flush=True)
        run_task(task, automated=True)
    print("\nTasks 1-9: all checks passed.", flush=True)
    if shutil.which("node"):
        print("\n=== Tasks 10-11 (WebAssembly) ===", flush=True)
        subprocess.run(["node", str(ROOT/"tools/test_wasm.js")], check=True)
        subprocess.run(["node", str(ROOT/"tools/test_page.js")], check=True)
    else:
        print("Tasks 10-11: open wasm/index.html in your browser (Node.js is optional).")
    print("Done.")

if __name__ == "__main__":
    main()
