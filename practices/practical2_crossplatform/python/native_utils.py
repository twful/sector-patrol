"""ctypes binding for the single portable C dynamic library."""
import ctypes as C
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / Path(os.environ.get("PR2_BUILD_DIR", "build"))
LIBRARY = BUILD / ("native.dll" if os.name == "nt" else "libnative.so")
lib = C.CDLL(str(LIBRARY.resolve()))
DoublePtr = C.POINTER(C.c_double)

lib.rnd_seed.argtypes = [C.c_uint32]
lib.rnd_seed.restype = None
lib.rnd.argtypes = []
lib.rnd.restype = C.c_uint32
lib.sum.argtypes = [DoublePtr, C.c_size_t]
lib.sum.restype = C.c_double
lib.rsqrt.argtypes = [C.c_float]
lib.rsqrt.restype = C.c_float
lib.smooth.argtypes = [DoublePtr, DoublePtr, C.c_size_t, C.c_double]
lib.smooth.restype = C.c_int


def seed(value):
    if not isinstance(value, int) or not 0 <= value <= 0xFFFFFFFF:
        raise ValueError("seed must be uint32")
    lib.rnd_seed(value)


def rnd():
    return lib.rnd()


def sum_values(values):
    values = list(values)
    data = (C.c_double * len(values))(*values)
    return lib.sum(data, len(data))


def rsqrt(x):
    return lib.rsqrt(x)


def smooth(values, alpha):
    values = list(values)
    data = (C.c_double * len(values))(*values)
    out = (C.c_double * len(values))()
    if lib.smooth(data, out, len(data), alpha):
        raise ValueError("alpha must be between 0 and 1")
    return list(out)
