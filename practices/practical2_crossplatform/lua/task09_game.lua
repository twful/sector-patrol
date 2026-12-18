-- Collect the yellow energy cells while dodging moving red obstacles.
-- All rules and drawing live here; C only provides the engine API.
local e = require("engine")
local player, target, enemies, score, remaining, gameover
local restart_was_down = false

local function overlap(a, b)
    return a.x < b.x + b.w and a.x + a.w > b.x
       and a.y < b.y + b.h and a.y + a.h > b.y
end

local function move_target()
    for _ = 1, 200 do
        target.x = math.random(40, 740)
        target.y = math.random(82, 550)
        local safe = not overlap(player, target)
        for _, enemy in ipairs(enemies) do
            if overlap(enemy, target) then safe = false end
        end
        if safe then return end
    end
end

local function reset()
    player = {x = 385, y = 420, w = 30, h = 30}
    target = {x = 80, y = 150, w = 22, h = 22}
    enemies = {
        {x = 75, y = 170, w = 48, h = 28, vx = 160},
        {x = 710, y = 295, w = 55, h = 28, vx = -210},
        {x = 125, y = 500, w = 40, h = 28, vx = 180},
    }
    score, remaining, gameover = 0, 30, false
    move_target()
end

function init()
    math.randomseed(os.time())
    reset()
end

function update(dt)
    local restart_down = e.key("R")
    if restart_down and not restart_was_down then reset() end
    restart_was_down = restart_down

    if not gameover then
        local dx, dy = 0, 0
        if e.key("Left") or e.key("A") then dx = dx - 1 end
        if e.key("Right") or e.key("D") then dx = dx + 1 end
        if e.key("Up") or e.key("W") then dy = dy - 1 end
        if e.key("Down") or e.key("S") then dy = dy + 1 end
        if dx ~= 0 and dy ~= 0 then dx, dy = dx * 0.7071, dy * 0.7071 end
        player.x = math.max(18, math.min(752, player.x + 260 * dt * dx))
        player.y = math.max(66, math.min(552, player.y + 260 * dt * dy))
        for _, enemy in ipairs(enemies) do
            enemy.x = enemy.x + enemy.vx * dt
            if enemy.x < 18 then
                enemy.x, enemy.vx = 18, math.abs(enemy.vx)
            elseif enemy.x > 782 - enemy.w then
                enemy.x, enemy.vx = 782 - enemy.w, -math.abs(enemy.vx)
            end
            if overlap(player, enemy) then gameover = true end
        end
        if not gameover and overlap(player, target) then
            score = score + 1
            move_target()
        end
        remaining = math.max(0, remaining - dt)
        if remaining <= 0 then gameover = true end
    end
    local status = gameover and "GAME OVER - R restart" or "WASD / arrows - R restart"
    e.title(string.format("Task 9 - Energy Run | Score: %d | Time: %02d | %s",
        score, math.ceil(remaining), status))
end

function draw()
    e.clear(13, 23, 38)
    e.rect(12, 60, 776, 528, 32, 46, 65)
    for x = 20, 780, 40 do e.rect(x, 66, 1, 516, 43, 61, 81) end
    for y = 66, 580, 40 do e.rect(18, y, 764, 1, 43, 61, 81) end
    e.rect(18, 19, 764, 22, 38, 53, 70)
    e.rect(18, 19, 764 * remaining / 30, 22, 79, 205, 166)
    for i = 1, math.min(score, 50) do
        e.rect(20 + (i - 1) * 15, 47, 10, 7, 250, 203, 72)
    end
    e.rect(target.x - 4, target.y - 4, target.w + 8, target.h + 8, 131, 94, 37)
    e.rect(target.x, target.y, target.w, target.h, 250, 203, 72)
    for _, enemy in ipairs(enemies) do
        e.rect(enemy.x, enemy.y, enemy.w, enemy.h, 219, 80, 83)
        e.rect(enemy.x + 5, enemy.y + 5, enemy.w - 10, 5, 250, 152, 145)
    end
    e.rect(player.x, player.y, player.w, player.h, 79, 205, 166)
    e.rect(player.x + 6, player.y + 6, 18, 18, 184, 255, 220)
    if gameover then
        e.rect(260, 240, 280, 120, 10, 17, 26)
        e.rect(275, 255, 250, 90, 219, 80, 83)
        e.rect(383, 272, 34, 36, 255, 255, 255)
        e.rect(383, 316, 34, 12, 255, 255, 255)
    end
end
