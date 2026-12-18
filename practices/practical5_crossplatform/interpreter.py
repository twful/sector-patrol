"""Run UVM machine code and save a memory range in the required format."""
import argparse
import importlib
from pathlib import Path
from uvm.model import UVMError
from uvm.dumps import write_dump

def make_machine(task, data):
    module = importlib.import_module(f"task{task}.machine")
    return module.TaskMachine(data)

def execute_file(task, input_path, output_path, start, end, trace=False):
    data = Path(input_path).read_bytes()
    # Read all bytes into the unified program/data memory before fetch.
    machine = make_machine(task, data)
    machine.run(trace=trace)
    rows = write_dump(task, output_path, machine.memory, start, end)
    return machine, rows

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", required=True, choices=(1, 2, 3), type=int)
    parser.add_argument("-i", "--input", required=True, type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    parser.add_argument("--range", nargs=2, required=True, type=int, metavar=("START", "END"),
                        help="Inclusive memory cell range")
    parser.add_argument("--trace", action="store_true", help="Display executed instructions")
    args = parser.parse_args()
    try:
        machine, rows = execute_file(args.task, args.input, args.output, *args.range, trace=args.trace)
        print(f"Executed: {machine.executed} instructions")
        print(f"Memory [{args.range[0]}..{args.range[1]}]:")
        for row in rows:
            print(f"{row['address']}: {row['value']}")
        print(f"Dump: {args.output}")
    except (OSError, UVMError) as exc:
        parser.exit(1, f"Error: {exc}\n")

if __name__ == "__main__":
    main()
