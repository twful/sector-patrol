/*
 * Portable bytecode interpreter. No OS, graphics or game rules here.
 * Each instruction is 4 bytes: opcode, then signed LE 24-bit operand.
 * Only 32-bit int arithmetic in a bounded domain; no libc required.
 *
 * Return codes: 0=OK, -1=invalid opcode, -2=stack error,
 * -3=invalid address/operand, -4=instruction budget exhausted,
 * -5=invalid program length or PC. Each run starts with an empty stack.
 */
int code[8192];
int ram[128];
int stack[64];
int code_length;

int vm_reset(void) {
    int i = 0;
    while (i < 128) {
        ram[i] = 0;
        i = i + 1;
    }
    return 0;
}

int vm_load_byte(int index, int value) {
    if (index < 0 || index >= 8192 || value < 0 || value > 255) {
        return -3;
    }
    code[index] = value;
    return 0;
}

int vm_set_length(int size) {
    if (size <= 0 || size > 8192 || size % 4 != 0) {
        return -5;
    }
    code_length = size;
    return 0;
}

int vm_read(int index) {
    if (index < 0 || index >= 128) {
        return 0;
    }
    return ram[index];
}

int vm_write(int index, int value) {
    if (index < 0 || index >= 128 || value < -1000000 || value > 1000000) {
        return -3;
    }
    ram[index] = value;
    return 0;
}

int vm_run(int input) {
    int pc = 0;
    int sp = 0;
    int fuel = 4096;
    int op = 0;
    int arg = 0;
    int a = 0;
    int b = 0;
    int value = 0;
    if (input < 0 || input > 15) {
        return -3;
    }
    ram[0] = input;
    while (fuel > 0) {
        if (pc < 0 || pc >= code_length || pc % 4 != 0) {
            return -5;
        }
        fuel = fuel - 1;
        op = code[pc];
        arg = code[pc + 1] + code[pc + 2] * 256 + code[pc + 3] * 65536;
        if (arg >= 8388608) {
            arg = arg - 16777216;
        }
        pc = pc + 4;

        if (op == 0) { /* HALT */
            if (arg != 0 || sp != 0) {
                return -2;
            }
            return 0;
        } else if (op == 1) { /* PUSH */
            if (arg < -1000000 || arg > 1000000) {
                return -3;
            }
            if (sp >= 64) {
                return -2;
            }
            stack[sp] = arg;
            sp = sp + 1;
        } else if (op == 2) { /* LOAD */
            if (arg < 0 || arg >= 128) {
                return -3;
            }
            if (sp >= 64) {
                return -2;
            }
            stack[sp] = ram[arg];
            sp = sp + 1;
        } else if (op == 3) { /* STORE */
            if (arg < 0 || arg >= 128) {
                return -3;
            }
            if (sp < 1) {
                return -2;
            }
            sp = sp - 1;
            ram[arg] = stack[sp];
        } else if (op == 4) { /* LOADX */
            if (arg != 0 || sp < 1) {
                return -2;
            }
            value = stack[sp - 1];
            if (value < 0 || value >= 128) {
                return -3;
            }
            stack[sp - 1] = ram[value];
        } else if (op == 5) { /* STOREX: address below value */
            if (arg != 0 || sp < 2) {
                return -2;
            }
            sp = sp - 2;
            value = stack[sp];
            if (value < 0 || value >= 128) {
                return -3;
            }
            ram[value] = stack[sp + 1];
        } else if (op >= 6 && op <= 11) { /* ADD SUB EQ LT GT AND */
            if (arg != 0 || sp < 2) {
                return -2;
            }
            sp = sp - 2;
            a = stack[sp];
            b = stack[sp + 1];
            if (op == 6) {
                value = a + b;
            } else if (op == 7) {
                value = a - b;
            } else if (op == 8) {
                value = a == b;
            } else if (op == 9) {
                value = a < b;
            } else if (op == 10) {
                value = a > b;
            } else {
                value = a & b;
            }
            if (value < -1000000 || value > 1000000) {
                return -3;
            }
            stack[sp] = value;
            sp = sp + 1;
        } else if (op == 12 || op == 13) { /* JMP JZ */
            if (arg < 0 || arg >= code_length || arg % 4 != 0) {
                return -5;
            }
            if (op == 12) {
                pc = arg;
            } else {
                if (sp < 1) {
                    return -2;
                }
                sp = sp - 1;
                if (stack[sp] == 0) {
                    pc = arg;
                }
            }
        } else {
            return -1;
        }
    }
    return -4;
}
