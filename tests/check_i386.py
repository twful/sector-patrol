"""Execute actual i386 ELF using a compatible Linux kernel or qemu-i386."""
import argparse
from pathlib import Path
import subprocess
from tests.model import Model

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--runner",help="Optional emulator, e.g. qemu-i386")
    parser.add_argument("--binary",default="build/sector_patrol32")
    args=parser.parse_args()
    binary=Path(args.binary).resolve()
    for keys in ["a"*20+"d"*5+"f"+"."*7, "."*230,"a"*30+"r"+"d"*2]:
        model=Model()
        for k in keys: model.step({"a":1,"d":2,"f":4,"r":8}.get(k,0))
        result=subprocess.check_output([*([args.runner] if args.runner else []),str(binary),"--script",keys],text=True).strip()
        expected=f"phase={model.phase} score={model.score} player={model.player} remaining={model.remaining}"
        assert result==expected,(result,expected)
    print("i386: three actual executable integration tests passed")

if __name__=="__main__":
    main()
