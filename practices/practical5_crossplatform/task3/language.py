"""Task 3: CSV assembly syntax for the accumulator machine."""
import csv
import io
from uvm.model import Field, Spec, ISA, UVMError, parse_int

ISA3 = ISA(8, [
    Spec("ldi", 143, 5, (Field("constant", 31, True),)),
    Spec("ld", 227, 3, (Field("offset", 11),)),
    Spec("st", 251, 5, (Field("address", 31),)),
    Spec("sgn", 48, 5, (Field("address", 31),)),
])

def parse(source):
    program = []
    try:
        rows = csv.reader(io.StringIO(source), strict=True)
        for row in rows:
            if not row or not any(cell.strip() for cell in row):
                continue
            if row[0].strip().startswith("#"):
                continue
            # Optional header: op,arg.
            if [cell.strip().lower() for cell in row] == ["op", "arg"]:
                continue
            try:
                program.append(ISA3.instruction(row[0].strip(), [parse_int(v) for v in row[1:]]))
            except UVMError as exc:
                raise UVMError(f"CSV line {rows.line_num}: {exc}") from exc
    except csv.Error as exc:
        raise UVMError(f"Invalid CSV: {exc}") from exc
    return program
