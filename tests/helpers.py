from pathlib import Path
from assembler import read_source
from uvm.codec import assemble, disassemble, encode_instruction
from uvm.registry import isa_for

ROOT = Path(__file__).resolve().parents[1]
EXTENSIONS = {1: "asm", 2: "json", 3: "csv"}

def source_path(task, name):
    return ROOT / f"task{task}" / "examples" / f"{name}.{EXTENSIONS[task]}"

def check_encoding(test, task, fields, reference):
    isa = isa_for(task)
    program = read_source(task, source_path(task, "spec"))
    test.assertEqual([x.field_values() for x in program], fields)
    test.assertEqual([encode_instruction(x, isa) for x in program],
                     [bytes.fromhex(s) for s in reference])
    code = assemble(program, isa)
    test.assertEqual(disassemble(code, isa), program)
    test.assertEqual(code, b"".join(bytes.fromhex(s) for s in reference))

def execute_example(task, name):
    from interpreter import make_machine
    code = assemble(read_source(task, source_path(task, name)), isa_for(task))
    return make_machine(task, code).run()

def cells(machine, start, size):
    return [machine.memory.read(i) for i in range(start, start + size)]
