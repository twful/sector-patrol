"""Command-line assembler for tasks 1, 2 and 3."""
import argparse
from pathlib import Path
from uvm.model import UVMError
from uvm.codec import assemble, encode_instruction, hex_bytes
from uvm.registry import language_for, isa_for

def read_source(task, path):
    return language_for(task).parse(Path(path).read_text(encoding="utf-8-sig"))

def show_ir(program):
    for i, instruction in enumerate(program):
        fields = ", ".join(f"{key}={value}" for key, value in instruction.field_values().items())
        print(f"{i:02d}: {fields}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, required=True, choices=(1, 2, 3))
    parser.add_argument("-i", "--input", required=True, type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--test", action="store_true", help="Print IR fields and encoded bytes")
    parser.add_argument("--ir-only", action="store_true", help="Stage 1: show intermediate representation only")
    args = parser.parse_args()
    try:
        program = read_source(args.task, args.input)
        isa = isa_for(args.task)
        if args.test or args.ir_only:
            print("Intermediate representation:")
            show_ir(program)
        if args.ir_only:
            return
        data = assemble(program, isa)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(data)
        if args.test:
            print("Machine code:")
            for i, instruction in enumerate(program):
                print(f"{i:02d}: {hex_bytes(encode_instruction(instruction, isa))}")
        print(f"Output: {args.output}")
        print(f"Size: {len(data)} bytes")
    except (OSError, UVMError) as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
