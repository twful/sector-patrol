/* Host-independent terminal renderer. Only reads VM state. */
#include "game.h"
#include "vm.h"
#include "terminal_shared.h"

struct Buffer { char *data; int cap; int size; };
static void append_char(struct Buffer *b, char c) {
    if (b->size < b->cap) {
        b->data[b->size++] = c;
    }
}
static void append_text(struct Buffer *b, const char *s) {
    while (*s) append_char(b,*s++);
}
static void append_number(struct Buffer *b, int v) {
    char digits[12];
    int n = 0;
    if (v < 0) { append_char(b,'-'); v = -v; }
    do { digits[n++] = (char)('0' + v % 10); v /= 10; } while (v);
    while (n > 0) append_char(b,digits[--n]);
}
int render_summary(char *out, int cap) {
    struct Buffer b = {out,cap,0};
    append_text(&b,"phase="); append_number(&b,vm_read(PHASE));
    append_text(&b," score="); append_number(&b,vm_read(SCORE));
    append_text(&b," player="); append_number(&b,vm_read(PLAYER_X));
    append_text(&b," remaining="); append_number(&b,vm_read(REMAINING));
    append_char(&b,'\n');
    return b.size;
}
int render_frame(char *out, int cap) {
    struct Buffer b = {out,cap,0};
    char grid[FIELD_H][FIELD_W];
    int x,y,i;
    for (y=0;y<FIELD_H;++y) for (x=0;x<FIELD_W;++x)
        grid[y][x] = ((x*13+y*7)%29==0) ? '.' : ' ';
    for (i=0;i<DRONE_COUNT;++i) {
        x=vm_read(DRONE_X+i);
        y=vm_read(DRONE_Y+i);
        if (vm_read(ALIVE+i) && x>=0 && x<FIELD_W && y>=0 && y<FIELD_H)
            grid[y][x]='V';
    }
    x=vm_read(SHOT_X); y=vm_read(SHOT_Y);
    if (x>=0 && x<FIELD_W && y>=0 && y<FIELD_H) grid[y][x]='|';
    x=vm_read(PLAYER_X);
    if (x>=0 && x<FIELD_W) grid[SHIP_Y][x]='^';
    append_text(&b,"\033[H\033[2JSECTOR PATROL    SCORE ");
    append_number(&b,vm_read(SCORE));
    append_text(&b,"    DRONES ");
    append_number(&b,vm_read(REMAINING));
    append_char(&b,'\n');
    append_char(&b,'+');
    for (x=0;x<FIELD_W;++x) append_char(&b,'-');
    append_text(&b,"+\n");
    for (y=0;y<FIELD_H;++y) {
        append_char(&b,'|');
        for (x=0;x<FIELD_W;++x) append_char(&b,grid[y][x]);
        append_text(&b,"|\n");
    }
    append_char(&b,'+');
    for (x=0;x<FIELD_W;++x) append_char(&b,'-');
    append_text(&b,"+\n");
    if (vm_read(PHASE)==2) append_text(&b,"SECTOR CLEAR! Press R.\n");
    else if (vm_read(PHASE)==3) append_text(&b,"PATROL LOST. Press R.\n");
    else append_text(&b,"A/D or arrows   SPACE fire\n");
    append_text(&b,"R restart   Q quit\n");
    return b.size;
}
int key_mask(int ch) {
    if (ch=='a' || ch=='A') return KEY_LEFT;
    if (ch=='d' || ch=='D') return KEY_RIGHT;
    if (ch==' ' || ch=='f' || ch=='F') return KEY_FIRE;
    if (ch=='r' || ch=='R') return KEY_RESTART;
    return 0;
}
int script_run(const char *script) {
    while (*script) {
        if (game_step(key_mask(*script++)) != 0) return 1;
    }
    return 0;
}
