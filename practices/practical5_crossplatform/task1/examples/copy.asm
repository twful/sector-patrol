; Copy array [12, -7, 0, 25] from 1000..1003 to 1100..1103
ldi r0, 1000
ldi r1, 1100
ldi r2, 12
st 0, r0, r2
ldi r2, -7
st 1, r0, r2
ldi r2, 0
st 2, r0, r2
ldi r2, 25
st 3, r0, r2
ldi r3, 1000
ld r4, r3
st 0, r1, r4
ldi r3, 1001
ld r4, r3
st 1, r1, r4
ldi r3, 1002
ld r4, r3
st 2, r1, r4
ldi r3, 1003
ld r4, r3
st 3, r1, r4
