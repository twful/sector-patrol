print("sum({1, 2, 3, 4, 5}) =", sum({1, 2, 3, 4, 5}))
print("sum({}, 10) =", sum({}, 10))
print("sum({1.5, 2.5}, 10) =", sum({1.5, 2.5}, 10))
local i = 0
local function next_number()
    i = i + 1
    if i <= 3 then return i end
end
assert(sum(next_number) == 6)
assert(sum({1, 2, 3}, 4) == 10)
assert(sum({}) == 0)
assert(math.type(sum({1, 2, 3})) == "integer")
assert(sum({9007199254740993, 1}) == 9007199254740994)
print("Task 5: PASS")
