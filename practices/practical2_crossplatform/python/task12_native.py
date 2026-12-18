from native_utils import seed, rnd, sum_values, rsqrt, smooth

seed(1)
r = rnd()
s = sum_values([1, 2, 3, 4])
q = rsqrt(4)
y = smooth([10, 20, 30, 40], 0.5)
print("rnd =", r)
print("sum =", s)
print("rsqrt(4) =", q)
print("smooth =", y)
assert r == 270369 and s == 10 and abs(q - 0.5) < 0.002
assert y == [10, 15, 22.5, 31.25]
print("Task 12 / Python: PASS")
