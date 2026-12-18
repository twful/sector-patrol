/* Freestanding i386 Linux terminal host. Only kernel system calls, no libc. */
#include "game.h"
#include "terminal_shared.h"

typedef unsigned int u32;
struct linux_termios {
    u32 iflag,oflag,cflag,lflag;
    unsigned char line,cc[19];
};
struct linux_timespec { int sec,nsec; };

static int syscall3(int nr,int a,int b,int c) {
    int result;
    __asm__ volatile ("int $0x80" : "=a"(result) : "0"(nr),"b"(a),"c"(b),"d"(c) : "memory","cc");
    return result;
}
static int write_all(const char *p,int n) {
    while (n>0) {
        int done=syscall3(4,1,(int)p,n);
        if (done<=0) return 1;
        p+=done; n-=done;
    }
    return 0;
}
static int text(const char *p) {
    int n=0;
    while (p[n]) ++n;
    return write_all(p,n);
}
static int equal(const char *a,const char *b) {
    while (*a && *a==*b) {++a;++b;}
    return *a==*b;
}
int linux32_main(int argc,char **argv) {
    char frame[FRAME_CAPACITY];
    struct linux_termios before,raw;
    struct linux_timespec tick={0,100000000};
    int size,quit=0,status=0,escape=0,i;
    unsigned char ch;
    if (game_start()!=0) { text("VM initialization failed\n"); return 1; }
    if (argc==3 && equal(argv[1],"--script")) {
        status=script_run(argv[2]);
        size=render_summary(frame,FRAME_CAPACITY);
        write_all(frame,size);
        return status;
    }
    if (argc!=1) { text("Usage: sector_patrol32 [--script KEYS]\n");return 2; }
    if (syscall3(54,0,0x5401,(int)&before)<0) {
        text("Interactive terminal required; use --script otherwise.\n");return 2;
    }
    /* Copy the kernel termios layout without relying on memcpy. */
    for (i=0;i<(int)sizeof(raw);++i) ((char*)&raw)[i]=((char*)&before)[i];
    raw.lflag &= ~(1u|2u|8u); /* ISIG, ICANON, ECHO; Ctrl-C handled as input */
    raw.cc[5]=0; raw.cc[6]=0; /* VTIME, VMIN */
    if (syscall3(54,0,0x5402,(int)&raw)<0) return 2;
    text("\033[?25l");
    while (!quit) {
        int mask=0;
        size=render_frame(frame,FRAME_CAPACITY);
        if (write_all(frame,size)) { status=1; break; }
        syscall3(162,(int)&tick,0,0);
        while (syscall3(3,0,(int)&ch,1)==1) {
            if (escape==1) escape=(ch=='[')?2:0;
            else if (escape==2) {
                if (ch=='D') mask|=KEY_LEFT;
                if (ch=='C') mask|=KEY_RIGHT;
                escape=0;
            } else if (ch==27) escape=1;
            else if (ch=='q' || ch=='Q' || ch==3) quit=1;
            else mask|=key_mask(ch);
        }
        if (game_step(mask)!=0) { status=1;break; }
    }
    text("\033[?25h\n");
    syscall3(54,0,0x5402,(int)&before);
    return status;
}
