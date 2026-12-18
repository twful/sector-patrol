; Example 3 : abs([0, -1, -2, -3, -4, -5, -6, -7])
; Source: 1000..1007; destination: 1100..1107
ldi r0, 1000
ldi r1, 0
st 0, r0, r1
ldi r1, -1
st 1, r0, r1
ldi r1, -2
st 2, r0, r1
ldi r1, -3
st 3, r0, r1
ldi r1, -4
st 4, r0, r1
ldi r1, -5
st 5, r0, r1
ldi r1, -6
st 6, r0, r1
ldi r1, -7
st 7, r0, r1
ldi r2, 1000
ld r3, r2
ldi r4, 1100
abs r4, r3
ldi r2, 1001
ld r3, r2
ldi r4, 1101
abs r4, r3
ldi r2, 1002
ld r3, r2
ldi r4, 1102
abs r4, r3
ldi r2, 1003
ld r3, r2
ldi r4, 1103
abs r4, r3
ldi r2, 1004
ld r3, r2
ldi r4, 1104
abs r4, r3
ldi r2, 1005
ld r3, r2
ldi r4, 1105
abs r4, r3
ldi r2, 1006
ld r3, r2
ldi r4, 1106
abs r4, r3
ldi r2, 1007
ld r3, r2
ldi r4, 1107
abs r4, r3
