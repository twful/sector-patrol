"""Verify actual ELF classes and machine IDs of the two Linux executables."""
from pathlib import Path
import sys
import struct
def check(path,elf_class,arch):
    raw=Path(path).read_bytes()
    assert raw[:4]==b"\x7fELF",path
    assert raw[4]==elf_class and raw[5]==1,path
    assert struct.unpack_from("<H",raw,18)[0]==arch,path
    print(f"{path}: ELF{32 if elf_class==1 else 64}, machine={arch} — verified")
if __name__=="__main__":
    check(sys.argv[1],2,62)
    check(sys.argv[2],1,3)
