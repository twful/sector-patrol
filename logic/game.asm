; Sector Patrol: all game state transitions are defined here.
; State layout (cell 0 is the host input mask).
.equ INPUT 0
.equ PHASE 1
.equ PLAYER_X 2
.equ SHOT_X 3
.equ SHOT_Y 4
.equ SCORE 5
.equ CLOCK 6
.equ REMAINING 7
.equ I 8
.equ TEMP_Y 9
.equ DRONE_X 16
.equ DRONE_Y 24
.equ ALIVE 32
.equ N 6
.equ WIDTH 32
.equ LAST_X 31
.equ FLOOR 18
.equ DROP_INTERVAL 12

; Phase 0: initialise. Phase 1: playing. 2: won. 3: lost.
load PHASE
push 0
eq
jz check_restart
jmp init

check_restart:
load INPUT
push 8
and
jz check_active
jmp init

check_active:
load PHASE
push 1
eq
jz idle
jmp movement

idle:
halt

init:
push 1
store PHASE
push 15
store PLAYER_X
push 15
store SHOT_X
push -1
store SHOT_Y
push 0
store SCORE
push 0
store CLOCK
push N
store REMAINING
; Original staggered drone positions. x: 3, 8, 13, 18, 23, 28.
; Arrays use cells 16..21, 24..29, 32..37.
push 3
store 16
push 1
store 24
push 1
store 32
push 8
store 17
push 3
store 25
push 1
store 33
push 13
store 18
push 0
store 26
push 1
store 34
push 18
store 19
push 2
store 27
push 1
store 35
push 23
store 20
push 1
store 28
push 1
store 36
push 28
store 21
push 3
store 29
push 1
store 37
halt

movement:
; Simultaneous left/right cancels. Horizontal movement stays in bounds.
load INPUT
push 3
and
push 1
eq
jz move_right
load PLAYER_X
push 0
gt
jz move_right
load PLAYER_X
push 1
sub
store PLAYER_X

move_right:
load INPUT
push 3
and
push 2
eq
jz projectile
load PLAYER_X
push LAST_X
lt
jz projectile
load PLAYER_X
push 1
add
store PLAYER_X

projectile:
; At most one active pulse; -1 is inactive.
load SHOT_Y
push 0
lt
jz advance_pulse
load INPUT
push 4
and
jz drones
load PLAYER_X
store SHOT_X
push 17
store SHOT_Y
jmp collision_start

advance_pulse:
load SHOT_Y
push 1
sub
store SHOT_Y
load SHOT_Y
push 0
lt
jz collision_start
jmp drones

collision_start:
push 0
store I
collision_loop:
load I
push N
lt
jz drones
push ALIVE
load I
add
loadx
jz next_collision
push DRONE_X
load I
add
loadx
load SHOT_X
eq
jz next_collision
push DRONE_Y
load I
add
loadx
store TEMP_Y
; Check the swept one-cell segment (current and previous pulse position).
load TEMP_Y
load SHOT_Y
eq
jz check_previous
jmp hit
check_previous:
load TEMP_Y
load SHOT_Y
push 1
add
eq
jz next_collision

hit:
push ALIVE
load I
add
push 0
storex
push -1
store SHOT_Y
load SCORE
push 10
add
store SCORE
load REMAINING
push 1
sub
store REMAINING
load REMAINING
jz win
jmp drones

next_collision:
load I
push 1
add
store I
jmp collision_loop

win:
push 2
store PHASE
halt

drones:
; Move live drones down one row every DROP_INTERVAL ticks.
load CLOCK
push 1
add
store CLOCK
load CLOCK
push DROP_INTERVAL
lt
jz descend
halt

descend:
push 0
store CLOCK
push 0
store I

descend_loop:
load I
push N
lt
jz idle
push ALIVE
load I
add
loadx
jz next_drone
push DRONE_Y
load I
add
loadx
push 1
add
store TEMP_Y
push DRONE_Y
load I
add
load TEMP_Y
storex
load TEMP_Y
push FLOOR
lt
jz lose

next_drone:
load I
push 1
add
store I
jmp descend_loop

lose:
push 3
store PHASE
halt
