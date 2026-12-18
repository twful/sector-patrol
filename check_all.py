"""Show all stages and verify regenerated executable binaries and dumps."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from uvm.demo_cases import EXT, DUMP_EXT, cases
from tests.vector_data import VECTORS

ROOT=Path(__file__).resolve().parent

def command(*args):
    print("$ python " + " ".join(map(str,args)), flush=True)
    subprocess.run([sys.executable,*map(str,args)], cwd=ROOT, check=True)

def read_dump(task,path):
    if task==1:
        root=ET.parse(path).getroot()
        return [(int(cell.attrib["address"]),int(cell.attrib["value"])) for cell in root.findall("cell")]
    if task==2:
        with path.open(newline="",encoding="utf-8") as file:
            return [(int(row["address"]),int(row["value"])) for row in csv.DictReader(file)]
    data=json.loads(path.read_text(encoding="utf-8"))
    return [(row["address"],row["value"]) for row in data["memory"]]

def demonstrate(task):
    print(f"\n=== TASK {task} ===",flush=True)
    src=Path(f"task{task}/examples")
    out=Path(f"build/task{task}")
    ref=ROOT/f"results/task{task}"
    print("\nStages 1-2: specification fields and machine code",flush=True)
    command("assembler.py","--task",task,"-i",src/f"spec.{EXT[task]}",
            "-o",out/"spec.bin","--test")
    assert (ROOT/out/"spec.bin").read_bytes()==(ref/"spec.bin").read_bytes()
    for name,bounds,wanted in cases(task):
        number={"copy":3,"alu":4}.get(name,5)
        print(f"\nStage {number}: {name}",flush=True)
        if name.startswith("vector"):
            print("Input:",VECTORS[task][int(name[-1])-1],flush=True)
            if task==2:
                print("Exponent: 153",flush=True)
        binary=out/f"{name}.bin"
        dump=out/f"{name}.{DUMP_EXT[task]}"
        command("assembler.py","--task",task,"-i",src/f"{name}.{EXT[task]}","-o",binary)
        command("interpreter.py","--task",task,"-i",binary,"-o",dump,"--range",*bounds)
        assert (ROOT/binary).read_bytes()==(ref/binary.name).read_bytes()
        expected_rows=list(zip(range(bounds[0],bounds[1]+1),wanted))
        assert read_dump(task,ROOT/dump)==expected_rows
        assert read_dump(task,ref/dump.name)==expected_rows
        print("PASS: binary and memory dump verified.",flush=True)
    print(f"\nTASK {task}: all five stages passed.",flush=True)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task",type=int,choices=(1,2,3),help="Show one task only")
    args=parser.parse_args()
    pattern=f"test_*_task{args.task}.py" if args.task else "test_*.py"
    suite=unittest.defaultTestLoader.discover(str(ROOT/"tests"),pattern=pattern,top_level_dir=str(ROOT))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful():
        return 1
    for task in ([args.task] if args.task else [1,2,3]):
        demonstrate(task)
    print("\nALL SELECTED CHECKS PASSED.")
    return 0

if __name__=="__main__":
    sys.exit(main())
