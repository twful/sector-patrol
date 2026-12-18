"""Two-pass assembler for the portable Sector Patrol VM."""
from pathlib import Path
import argparse

OPS = {"halt":0, "push":1, "load":2, "store":3, "loadx":4, "storex":5,
       "add":6, "sub":7, "eq":8, "lt":9, "gt":10, "and":11, "jmp":12, "jz":13}
ARG_OPS = {"push", "load", "store", "jmp", "jz"}

def assemble(source):
    symbols, program = {}, []
    for line_no, raw in enumerate(source.splitlines(),1):
        line=raw.split(";",1)[0].strip()
        if not line:
            continue
        def fail(reason):
            raise ValueError(f"line {line_no}: {reason}")
        if line.startswith(".equ "):
            parts=line.split()
            if len(parts)!=3 or not parts[1].isidentifier() or parts[1] in symbols:
                fail("bad or duplicate constant")
            try:
                symbols[parts[1]]=int(parts[2],0)
            except ValueError:
                fail("bad constant")
            continue
        if line.endswith(":"):
            label=line[:-1]
            if not label.isidentifier() or label in symbols:
                fail("bad or duplicate label")
            symbols[label]=len(program)*4
            continue
        parts=line.split()
        op=parts[0].lower()
        if op not in OPS or len(parts)!=(2 if op in ARG_OPS else 1):
            fail("unknown instruction or invalid operand count")
        program.append((line_no,op,parts[1] if len(parts)==2 else "0"))
    if not program or len(program)*4>8192:
        raise ValueError("program size must be 4..8192 bytes")
    result=bytearray()
    for line_no,op,token in program:
        try:
            arg=symbols[token] if token in symbols else int(token,0)
        except ValueError as exc:
            raise ValueError(f"line {line_no}: undefined operand {token}") from exc
        if not -8388608<=arg<=8388607:
            raise ValueError(f"line {line_no}: operand exceeds signed 24 bits")
        if op=="push" and not -1000000<=arg<=1000000:
            raise ValueError(f"line {line_no}: value outside VM range")
        if op in ("load","store") and not 0<=arg<128:
            raise ValueError(f"line {line_no}: invalid memory address")
        if op in ("jmp","jz") and (arg<0 or arg>=len(program)*4 or arg%4):
            raise ValueError(f"line {line_no}: invalid jump target")
        result.append(OPS[op])
        result.extend((arg & 0xFFFFFF).to_bytes(3,"little"))
    return bytes(result)

def write_header(path, data):
    rows=["/* Generated from logic/game.asm. Do not edit. */",
          "#ifndef LOGIC_CODE_H", "#define LOGIC_CODE_H",
          "static const unsigned char logic_code[] = {"]
    for i in range(0,len(data),16):
        rows.append("    "+", ".join(str(x) for x in data[i:i+16])+",")
    rows.extend(["};",f"#define LOGIC_SIZE {len(data)}","#endif",""])
    Path(path).write_text("\n".join(rows),encoding="ascii")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output",type=Path)
    parser.add_argument("--header",type=Path)
    args=parser.parse_args()
    data=assemble(args.source.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(data)
    if args.header:
        args.header.parent.mkdir(parents=True,exist_ok=True)
        write_header(args.header,data)
    print(f"Assembled {len(data)//4} instructions, {len(data)} bytes")

if __name__=="__main__":
    main()
