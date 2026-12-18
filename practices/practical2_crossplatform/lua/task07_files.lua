local directory = arg[1] or "tests/files"
local count = 0
local found = {}
print("Files in " .. directory .. ":")
for name in files(directory) do
    print(name)
    found[name] = true
    count = count + 1
end
print("Files:", count)
if directory == "tests/files" then
    assert(count == 2 and found["alpha.txt"] and found["beta.txt"])
end
print("Task 7: PASS")
