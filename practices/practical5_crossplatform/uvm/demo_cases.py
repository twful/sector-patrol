"""Demonstration case list, output address ranges, expected memory values."""
from tests.vector_data import VECTORS, VECTOR_RANGES, expected
EXT = {1:"asm", 2:"json", 3:"csv"}
DUMP_EXT = {1:"xml", 2:"csv", 3:"json"}
COPY_RANGES = {1:(1100,1103), 2:(200,203), 3:(1100,1103)}
COPY_EXPECTED = {1:[12,-7,0,25], 2:[12,7,0,25], 3:[12,-7,0,25]}
ALU_RANGES = {1:(1200,1202), 2:(200,201), 3:(1200,1202)}
ALU_EXPECTED = {1:[17,0,9], 2:[8,125], 3:[-1,0,1]}

def cases(task):
    yield "copy", COPY_RANGES[task], COPY_EXPECTED[task]
    yield "alu", ALU_RANGES[task], ALU_EXPECTED[task]
    for i, vector in enumerate(VECTORS[task],1):
        yield f"vector{i}", VECTOR_RANGES[task], expected(task, vector)
