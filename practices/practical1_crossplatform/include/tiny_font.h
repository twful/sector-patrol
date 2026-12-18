#ifndef TINY_FONT_H
#define TINY_FONT_H

#include <SDL.h>
#include <ctype.h>
#include <stddef.h>
#include <stdint.h>

/* Small built-in 5x7 font: no SDL_ttf or external font files are required. */
static const uint8_t tiny_font[][7] = {
    {14, 17, 17, 31, 17, 17, 17}, /* A */
    {30, 17, 17, 30, 17, 17, 30}, /* B */
    {14, 17, 16, 16, 16, 17, 14}, /* C */
    {30, 17, 17, 17, 17, 17, 30}, /* D */
    {31, 16, 16, 30, 16, 16, 31}, /* E */
    {31, 16, 16, 30, 16, 16, 16}, /* F */
    {14, 17, 16, 23, 17, 17, 15}, /* G */
    {17, 17, 17, 31, 17, 17, 17}, /* H */
    {14, 4, 4, 4, 4, 4, 14},      /* I */
    {7, 2, 2, 2, 18, 18, 12},     /* J */
    {17, 18, 20, 24, 20, 18, 17}, /* K */
    {16, 16, 16, 16, 16, 16, 31}, /* L */
    {17, 27, 21, 21, 17, 17, 17}, /* M */
    {17, 25, 21, 19, 17, 17, 17}, /* N */
    {14, 17, 17, 17, 17, 17, 14}, /* O */
    {30, 17, 17, 30, 16, 16, 16}, /* P */
    {14, 17, 17, 17, 21, 18, 13}, /* Q */
    {30, 17, 17, 30, 20, 18, 17}, /* R */
    {15, 16, 16, 14, 1, 1, 30},   /* S */
    {31, 4, 4, 4, 4, 4, 4},       /* T */
    {17, 17, 17, 17, 17, 17, 14}, /* U */
    {17, 17, 17, 17, 17, 10, 4},  /* V */
    {17, 17, 17, 21, 21, 21, 10}, /* W */
    {17, 17, 10, 4, 10, 17, 17},  /* X */
    {17, 17, 10, 4, 4, 4, 4},     /* Y */
    {31, 1, 2, 4, 8, 16, 31},     /* Z */
    {14, 17, 19, 21, 25, 17, 14}, /* 0 */
    {4, 12, 4, 4, 4, 4, 14},      /* 1 */
    {14, 17, 1, 2, 4, 8, 31},     /* 2 */
    {30, 1, 1, 14, 1, 1, 30},     /* 3 */
    {2, 6, 10, 18, 31, 2, 2},     /* 4 */
    {31, 16, 16, 30, 1, 1, 30},   /* 5 */
    {14, 16, 16, 30, 17, 17, 14}, /* 6 */
    {31, 1, 2, 4, 8, 8, 8},       /* 7 */
    {14, 17, 17, 14, 17, 17, 14}, /* 8 */
    {14, 17, 17, 15, 1, 1, 14},   /* 9 */
    {0, 0, 0, 0, 0, 0, 0},        /* space */
    {0, 4, 4, 31, 4, 4, 0},       /* + */
    {0, 0, 0, 31, 0, 0, 0},       /* - */
    {0, 0, 0, 0, 0, 4, 4},        /* . */
    {1, 2, 4, 8, 16, 0, 0},       /* / */
    {0, 4, 4, 0, 4, 4, 0},        /* : */
    {14, 17, 1, 2, 4, 0, 4},      /* ? */
    {14, 17, 1, 6, 4, 0, 4},      /* ! */
    {0, 0, 0, 0, 0, 0, 0}         /* fallback */
};

static size_t tiny_font_index(char character)
{
    unsigned char value = (unsigned char)toupper((unsigned char)character);

    if (value >= (unsigned char)'A' && value <= (unsigned char)'Z') {
        return (size_t)(value - (unsigned char)'A');
    }
    if (value >= (unsigned char)'0' && value <= (unsigned char)'9') {
        return 26U + (size_t)(value - (unsigned char)'0');
    }
    switch (value) {
        case ' ': return 36U;
        case '+': return 37U;
        case '-': return 38U;
        case '.': return 39U;
        case '/': return 40U;
        case ':': return 41U;
        case '?': return 42U;
        case '!': return 43U;
        default: return 44U;
    }
}

static void tiny_draw_text(SDL_Renderer *renderer, int x, int y,
                           const char *text, int scale, SDL_Color color)
{
    size_t i;
    int row;

    if (renderer == NULL || text == NULL || scale < 1) {
        return;
    }

    (void)SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a);
    for (i = 0U; text[i] != '\0'; ++i) {
        const uint8_t *glyph = tiny_font[tiny_font_index(text[i])];
        int column;

        for (row = 0; row < 7; ++row) {
            for (column = 0; column < 5; ++column) {
                if ((glyph[row] & (uint8_t)(1U << (4 - column))) != 0U) {
                    SDL_Rect pixel = {
                        x + (int)i * 6 * scale + column * scale,
                        y + row * scale,
                        scale,
                        scale
                    };
                    (void)SDL_RenderFillRect(renderer, &pixel);
                }
            }
        }
    }
}

#endif
