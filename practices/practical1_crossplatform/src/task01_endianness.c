#include <stdio.h>
#include <stddef.h>

static void print_data(const char *label, const void *data, size_t size)
{
    const unsigned char *bytes = (const unsigned char *)data;
    size_t i;

    printf("%s:", label);
    for (i = 0U; i < size; ++i) {
        printf(" 0x%02x", (unsigned int)bytes[i]);
    }
    putchar('\n');
}

int main(void)
{
    short s = 127;
    unsigned int i = 0xaabbccddU;
    long long ll = 42LL;
    double f = 0.5;

    print_data("s", &s, sizeof(s));
    print_data("i", &i, sizeof(i));
    print_data("ll", &ll, sizeof(ll));
    print_data("f", &f, sizeof(f));

    return 0;
}
