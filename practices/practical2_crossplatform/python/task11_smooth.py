"""Exponential smoothing: C/ctypes compared with Python."""
import ctypes as C
import math
import timeit
from native_utils import lib, smooth


def smooth_python(values, alpha):
    if not 0 <= alpha <= 1:
        raise ValueError("alpha must be between 0 and 1")
    if not values:
        return []
    out = [values[0]]
    for value in values[1:]:
        out.append(alpha * value + (1 - alpha) * out[-1])
    return out


if __name__ == "__main__":
    demo = [10, 20, 30, 40, 50]
    alpha = 0.5
    print("Input:", demo)
    print("Alpha:", alpha)
    print("C:", smooth(demo, alpha))
    print("Python:", smooth_python(demo, alpha))
    assert smooth(demo, alpha) == [10, 15, 22.5, 31.25, 40.625]
    assert smooth([], alpha) == []
    data = [float((i * 17) % 101) for i in range(100000)]
    reference = smooth_python(data, alpha)
    assert all(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
               for a, b in zip(smooth(data, alpha), reference))
    cdata = (C.c_double * len(data))(*data)
    out = (C.c_double * len(data))()
    jobs = [
        ("C + ctypes (including list conversion)", lambda: smooth(data, alpha)),
        ("C + ctypes (preallocated arrays)", lambda: lib.smooth(cdata, out, len(data), alpha)),
        ("Python (list input/output)", lambda: smooth_python(data, alpha)),
    ]
    for name, func in jobs:
        elapsed = min(timeit.repeat(func, repeat=5, number=10))
        print(f"{name}: {elapsed:.6f} s / 10 runs")
    print("Task 11: PASS")
