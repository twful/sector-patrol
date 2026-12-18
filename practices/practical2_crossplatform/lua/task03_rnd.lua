seed(1)
local expected = {270369, 67634689, 2647435461, 307599695, 2398689233}
for i, known in ipairs(expected) do
    local actual = rnd()
    print(i, actual)
    assert(actual == known, "xorshift32 mismatch")
end
print("Task 3: PASS")
