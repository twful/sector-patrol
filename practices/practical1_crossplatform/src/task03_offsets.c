#include <stddef.h>
#include <stdio.h>

struct data {
    char c;
    short s;
    double d;
};

#define PRINT_OFFSET(type, member) \
    printf("%s: %zu\n", #member, offsetof(type, member))

int main(void)
{
    PRINT_OFFSET(struct data, c);
    PRINT_OFFSET(struct data, s);
    PRINT_OFFSET(struct data, d);
    return 0;
}
