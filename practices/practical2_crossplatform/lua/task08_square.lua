local e = require("engine")

function init()
    e.title("Task 8 - Black square drawn in Lua")
end

function draw()
    e.clear(255, 255, 255)
    e.rect(190, 90, 420, 420, 0, 0, 0)
end
