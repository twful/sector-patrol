for _, n in ipairs({0, 10, 255, 4096, -42, math.mininteger, math.maxinteger}) do
    print(n, hex(n))
end
assert(hex(255) == "0xff")
assert(hex(-42) == "-0x2a")
assert(hex(math.mininteger) == "-0x8000000000000000")
print("Task 4: PASS")
