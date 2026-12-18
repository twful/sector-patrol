"""Independent expected input arrays and output locations for stage five."""
VECTORS = {
    1: [
        [-8, -5, -1, 0, 1, 2, 7, 12],
        [-100, 50, -25, 4, 0, -9, 99, -42],
        [0, -1, -2, -3, -4, -5, -6, -7],
    ],
    2: [
        [0, 1, 2, 3, 4, 5, 6, 7],
        [8, 9, 10, 11, 12, 13, 14, 15],
        [2, 3, 5, 7, 9, 11, 13, 17],
    ],
    3: [
        [-9, -1, 0, 4, 15],
        [100, 0, -100, 5, -2],
        [0, 0, -23, 42, -1],
    ],
}
VECTOR_RANGES = {1:(1100,1107), 2:(200,207), 3:(1000,1004)}

def expected(task, values):
    if task == 1:
        return [abs(v) for v in values]
    if task == 2:
        return [v ** 153 for v in values]
    if task == 3:
        return [(v > 0) - (v < 0) for v in values]
    raise ValueError(f"Unknown task: {task}")
