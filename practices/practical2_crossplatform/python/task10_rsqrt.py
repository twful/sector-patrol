"""Fast inverse square root via ctypes, compared with pure Python."""
import math
import struct
import timeit
from native_utils import rsqrt


def rsqrt_python(x):
    # Same magic constant and one Newton step; no C library call.
    if x == 0:
        return math.inf
    if x < 0 or math.isnan(x):
        return math.nan
    if math.isinf(x):
        return 0.0
    x = struct.unpack("<f", struct.pack("<f", x))[0]
    if x == 0:
        return math.inf
    if x < 2 ** -126:
        return 4096 * rsqrt_python(x * 2 ** 24)
    bits = struct.unpack("<I", struct.pack("<f", x))[0]
    y = struct.unpack("<f", struct.pack("<I", 0x5F3759DF - (bits >> 1)))[0]
    return y * (1.5 - 0.5 * x * y * y)


if __name__ == "__main__":
    print("x | C rsqrt | Python rsqrt | Exact")
    for x in (0.25, 1, 2, 4, 9, 100):
        a, b, exact = rsqrt(x), rsqrt_python(x), 1 / math.sqrt(x)
        print(f"{x:g} | {a:.8f} | {b:.8f} | {exact:.8f}")
        assert abs(a / exact - 1) < 0.002
        assert abs(a - b) < 1e-6 * max(1, exact)
    xs = [i / 10 + 0.1 for i in range(10000)]
    for name, func in (("C + ctypes", rsqrt), ("Python same algorithm", rsqrt_python),
                       ("Python math.sqrt (reference)", lambda x: 1 / math.sqrt(x))):
        elapsed = min(timeit.repeat(lambda: [func(x) for x in xs], repeat=5, number=10))
        print(f"{name}: {elapsed:.6f} s / 100000 calls")
    print("Task 10: PASS")
