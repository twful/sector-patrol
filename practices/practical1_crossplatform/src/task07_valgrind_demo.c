#include <stdio.h>
#include <stdlib.h>

/* This program intentionally writes one byte past the allocated block.
   It is a demonstration for Valgrind, not an example of correct C code. */
int main(void)
{
    unsigned char *buffer = (unsigned char *)malloc(4U);

    if (buffer == NULL) {
        fprintf(stderr, "Memory allocation failed.\n");
        return 1;
    }

    buffer[0] = 10U;
    buffer[1] = 20U;
    buffer[2] = 30U;
    buffer[3] = 40U;

    /* Intentional error: valid indexes are 0, 1, 2 and 3. */
    buffer[4] = 50U;
    printf("First byte: %u\n", (unsigned int)buffer[0]);

    free(buffer);
    return 0;
}
