#ifndef SECTOR_GAME_H
#define SECTOR_GAME_H
/* Renderer-facing state layout, no gameplay rules. See logic/game.asm. */
enum {
    VM_INPUT=0, PHASE=1, PLAYER_X=2, SHOT_X=3, SHOT_Y=4, SCORE=5,
    CLOCK=6, REMAINING=7, DRONE_X=16, DRONE_Y=24, ALIVE=32,
    DRONE_COUNT=6, FIELD_W=32, FIELD_H=20, SHIP_Y=18
};
enum { KEY_LEFT=1, KEY_RIGHT=2, KEY_FIRE=4, KEY_RESTART=8 };
/* Load bytecode and initialise VM, step a single tick. */
int game_start(void);
int game_step(int input);
#endif
