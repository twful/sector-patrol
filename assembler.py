"""Command-line assembler for tasks 1, 2 and 3."""
import argparse
import importlib
from pathlib import Path
from uvm.model import UVMError

def read_source(task, path):
    language = importlib.import_module(f"task{task}.language")
    return language.parse(Path(path).read_text(encoding="utf-8-sig"))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, required=True, choices=(1, 2, 3))
    parser.add_argument("-i", "--input", required=True, type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--test", action="store_true")
    parser.add_argument("--ir-only", action="store_true", help="Stage 1: show intermediate representation only")
    args = parser.parse_args()
    try:
        program = read_source(args.task, args.input)
        for i, instruction in enumerate(program):
            fields = ", ".join(f"{key}={value}" for key, value in instruction.field_values().items())
            print(f"{i:02d}: {fields}")
    except (OSError, UVMError) as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
