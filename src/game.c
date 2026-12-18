#include "game.h"
#include "vm.h"
#include "logic_code.h"

int game_start(void) {
    int i;
    vm_reset();
    for (i = 0; i < LOGIC_SIZE; ++i) {
        if (vm_load_byte(i, logic_code[i]) != 0) {
            return -3;
        }
    }
    if (vm_set_length(LOGIC_SIZE) != 0) {
        return -5;
    }
    return vm_run(0);
}

int game_step(int input) {
    return vm_run(input);
}
