/* Desktop console host: standard C + Windows/POSIX terminal primitives. */
#if !defined(_WIN32)
#define _POSIX_C_SOURCE 200809L
#endif
#include <stdio.h>
#include <string.h>
#include <signal.h>
#include "game.h"
#include "terminal_shared.h"
#ifdef _WIN32
#include <windows.h>
#include <conio.h>
#include <io.h>
#else
#include <unistd.h>
#include <termios.h>
#include <sys/select.h>
#include <time.h>
#endif

static volatile sig_atomic_t quitting;
static void stop(int unused) { (void)unused; quitting=1; }
#ifdef _WIN32
static DWORD old_out_mode;
static int have_out_mode;
static int terminal_init(void) {
    HANDLE out=GetStdHandle(STD_OUTPUT_HANDLE);
    if (!_isatty(_fileno(stdin))) return 0;
    if (GetConsoleMode(out,&old_out_mode)) {
        have_out_mode=1;
        SetConsoleMode(out,old_out_mode | ENABLE_VIRTUAL_TERMINAL_PROCESSING);
    }
    return 1;
}
static void terminal_restore(void) {
    if (have_out_mode) SetConsoleMode(GetStdHandle(STD_OUTPUT_HANDLE),old_out_mode);
}
static void sleep_tick(void) { Sleep(100); }
static int poll_keys(void) {
    int mask=0;
    while (_kbhit()) {
        int ch=_getch();
        if (ch==0 || ch==224) {
            ch=_getch();
            if (ch==75) mask|=KEY_LEFT;
            if (ch==77) mask|=KEY_RIGHT;
        } else if (ch=='q' || ch=='Q' || ch==3) quitting=1;
        else mask|=key_mask(ch);
    }
    return mask;
}
#else
static struct termios old_mode;
static int terminal_init(void) {
    struct termios mode;
    if (!isatty(STDIN_FILENO) || tcgetattr(STDIN_FILENO,&old_mode)!=0) return 0;
    mode=old_mode;
    mode.c_lflag &= (tcflag_t)~(ICANON|ECHO);
    mode.c_cc[VMIN]=0; mode.c_cc[VTIME]=0;
    return tcsetattr(STDIN_FILENO,TCSANOW,&mode)==0;
}
static void terminal_restore(void) { tcsetattr(STDIN_FILENO,TCSANOW,&old_mode); }
static void sleep_tick(void) {
    const struct timespec delay={0,100000000};
    nanosleep(&delay,NULL);
}
static int poll_keys(void) {
    int mask=0;
    static int escape_state;
    unsigned char ch;
    while (read(STDIN_FILENO,&ch,1)==1) {
        if (escape_state==1) {
            escape_state=(ch=='[') ? 2 : 0;
        } else if (escape_state==2) {
            if (ch=='D') mask|=KEY_LEFT;
            if (ch=='C') mask|=KEY_RIGHT;
            escape_state=0;
        } else if (ch==27) escape_state=1;
        else if (ch=='q' || ch=='Q' || ch==3) quitting=1;
        else mask|=key_mask(ch);
    }
    return mask;
}
#endif

int main(int argc,char **argv) {
    char frame[FRAME_CAPACITY];
    int size,status=0;
    if (game_start()!=0) { fputs("VM initialization failed\n",stderr); return 1; }
    if (argc==3 && strcmp(argv[1],"--script")==0) {
        status=script_run(argv[2]);
        size=render_summary(frame,FRAME_CAPACITY);
        fwrite(frame,1,(size_t)size,stdout);
        return status;
    }
    if (argc!=1) { fputs("Usage: sector_patrol [--script KEYS]\n",stderr); return 2; }
    if (!terminal_init()) {
        fputs("Run in an interactive terminal or use --script.\n",stderr);
        return 2;
    }
    signal(SIGINT,stop);
    signal(SIGTERM,stop);
    fputs("\033[?25l",stdout);
    while (!quitting) {
        size=render_frame(frame,FRAME_CAPACITY);
        fwrite(frame,1,(size_t)size,stdout);
        fflush(stdout);
        sleep_tick();
        if (game_step(poll_keys())!=0) { status=1; break; }
    }
    fputs("\033[?25h\n",stdout);
    fflush(stdout);
    terminal_restore();
    if (status) fputs("VM execution error\n",stderr);
    return status;
}
