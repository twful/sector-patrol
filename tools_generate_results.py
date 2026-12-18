"""Generate reproducible binary outputs and memory dumps for each task."""
import argparse
from pathlib import Path
from assembler import read_source
from interpreter import execute_file
from uvm.registry import isa_for
from uvm.codec import assemble
from uvm.demo_cases import EXT, DUMP_EXT, cases

ROOT = Path(__file__).resolve().parent

def produce(task, output_dir):
    output_dir = Path(output_dir) / f"task{task}"
    output_dir.mkdir(parents=True, exist_ok=True)
    spec = ROOT / f"task{task}" / "examples"
    isa = isa_for(task)
    def build(name):
        binary = assemble(read_source(task, spec / f"{name}.{EXT[task]}"), isa)
        path = output_dir / f"{name}.bin"
        path.write_bytes(binary)
        return path
    build("spec")
    for name, bounds, wanted in cases(task):
        path = build(name)
        _, rows = execute_file(task, path, output_dir / f"{name}.{DUMP_EXT[task]}", *bounds)
        assert [row["value"] for row in rows] == wanted, f"Wrong result: task {task}, {name}"
    print(f"Task {task}: 6 binaries, 5 dumps verified")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task", type=int, choices=(1,2,3))
    parser.add_argument("--output", type=Path, default=ROOT/"build")
    args = parser.parse_args()
    for task in ([args.task] if args.task else [1,2,3]):
        produce(task, args.output)

if __name__ == "__main__":
    main()
