#ifndef SECTOR_TERMINAL_SHARED_H
#define SECTOR_TERMINAL_SHARED_H
#define FRAME_CAPACITY 1600
int render_frame(char *out, int cap);
int render_summary(char *out, int cap);
int key_mask(int ch);
int script_run(const char *script);
#endif
