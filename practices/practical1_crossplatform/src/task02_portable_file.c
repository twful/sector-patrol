#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>

#define ARRAY_SIZE 8U
#define DATA_FILE "data.bin"

static const uint32_t source_data[ARRAY_SIZE] = {
    UINT32_C(0x0000000a), UINT32_C(1), UINT32_C(2), UINT32_C(3),
    UINT32_C(4), UINT32_C(5), UINT32_C(6), UINT32_C(7)
};

/* The file format is always little-endian, regardless of the host CPU. */
static int save_to_file(const char *filename, const uint32_t *array, size_t count)
{
    FILE *file = fopen(filename, "wb");
    size_t i;

    if (file == NULL) {
        perror("Cannot open output file");
        return 0;
    }

    for (i = 0U; i < count; ++i) {
        unsigned char bytes[4];
        bytes[0] = (unsigned char)(array[i] & UINT32_C(0xff));
        bytes[1] = (unsigned char)((array[i] >> 8U) & UINT32_C(0xff));
        bytes[2] = (unsigned char)((array[i] >> 16U) & UINT32_C(0xff));
        bytes[3] = (unsigned char)((array[i] >> 24U) & UINT32_C(0xff));

        if (fwrite(bytes, sizeof(bytes), 1U, file) != 1U) {
            perror("Cannot write data");
            (void)fclose(file);
            return 0;
        }
    }

    if (fclose(file) != 0) {
        perror("Cannot close output file");
        return 0;
    }

    return 1;
}

static int load_from_file(const char *filename, uint32_t *array, size_t count)
{
    FILE *file = fopen(filename, "rb");
    size_t i;

    if (file == NULL) {
        perror("Cannot open input file");
        return 0;
    }

    for (i = 0U; i < count; ++i) {
        unsigned char bytes[4];

        if (fread(bytes, sizeof(bytes), 1U, file) != 1U) {
            fprintf(stderr, "The input file is too short or cannot be read.\n");
            (void)fclose(file);
            return 0;
        }

        array[i] = (uint32_t)bytes[0]
                 | ((uint32_t)bytes[1] << 8U)
                 | ((uint32_t)bytes[2] << 16U)
                 | ((uint32_t)bytes[3] << 24U);
    }

    if (fclose(file) != 0) {
        perror("Cannot close input file");
        return 0;
    }

    return 1;
}

static void print_array(const uint32_t *array, size_t count)
{
    size_t i;

    for (i = 0U; i < count; ++i) {
        printf("%08" PRIx32 "\n", array[i]);
    }
}

int main(void)
{
    uint32_t loaded_data[ARRAY_SIZE];

    if (!save_to_file(DATA_FILE, source_data, ARRAY_SIZE)) {
        return 1;
    }

    if (!load_from_file(DATA_FILE, loaded_data, ARRAY_SIZE)) {
        return 1;
    }

    print_array(loaded_data, ARRAY_SIZE);
    return 0;
}
