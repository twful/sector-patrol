/* Linux i386 process entry, without libc. */
.section .text
.globl _start
.type _start,@function
_start:
    xor %ebp,%ebp
    mov (%esp),%eax
    lea 4(%esp),%edx
    and $-16,%esp
    sub $8,%esp
    push %edx
    push %eax
    call linux32_main
    mov %eax,%ebx
    mov $1,%eax
    int $0x80
.section .note.GNU-stack,"",@progbits
