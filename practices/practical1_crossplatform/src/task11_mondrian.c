#include <SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#define MAX_CELLS 128
#define MIN_CELL_SIZE 72

typedef struct Rectangle {
    int x;
    int y;
    int width;
    int height;
} Rectangle;

static Rectangle cells[MAX_CELLS];
static int cell_count = 0;

static void add_cell(Rectangle rectangle)
{
    if (cell_count < MAX_CELLS) {
        cells[cell_count] = rectangle;
        ++cell_count;
    }
}

static void subdivide(Rectangle rectangle, int depth)
{
    int can_split_vertical = rectangle.width >= MIN_CELL_SIZE * 2;
    int can_split_horizontal = rectangle.height >= MIN_CELL_SIZE * 2;
    int split_vertical;

    if (depth <= 0 || (!can_split_vertical && !can_split_horizontal) ||
        cell_count >= MAX_CELLS - 2 || (rand() % 100) < 27) {
        add_cell(rectangle);
        return;
    }

    if (!can_split_vertical) {
        split_vertical = 0;
    } else if (!can_split_horizontal) {
        split_vertical = 1;
    } else {
        split_vertical = rand() % 2;
    }

    if (split_vertical) {
        int cut = MIN_CELL_SIZE + rand() % (rectangle.width - 2 * MIN_CELL_SIZE + 1);
        Rectangle first = {rectangle.x, rectangle.y, cut, rectangle.height};
        Rectangle second = {rectangle.x + cut, rectangle.y,
                            rectangle.width - cut, rectangle.height};
        subdivide(first, depth - 1);
        subdivide(second, depth - 1);
    } else {
        int cut = MIN_CELL_SIZE + rand() % (rectangle.height - 2 * MIN_CELL_SIZE + 1);
        Rectangle first = {rectangle.x, rectangle.y, rectangle.width, cut};
        Rectangle second = {rectangle.x, rectangle.y + cut,
                            rectangle.width, rectangle.height - cut};
        subdivide(first, depth - 1);
        subdivide(second, depth - 1);
    }
}

static void draw_composition(SDL_Renderer *renderer)
{
    static const SDL_Color palette[] = {
        {245U, 242U, 228U, 255U},
        {205U, 35U, 35U, 255U},
        {30U, 65U, 150U, 255U},
        {244U, 205U, 45U, 255U},
        {245U, 242U, 228U, 255U}
    };
    int i;

    (void)SDL_SetRenderDrawColor(renderer, 245U, 242U, 228U, 255U);
    (void)SDL_RenderClear(renderer);

    for (i = 0; i < cell_count; ++i) {
        SDL_Rect border = {cells[i].x, cells[i].y,
                           cells[i].width, cells[i].height};
        SDL_Rect inside = {cells[i].x + 5, cells[i].y + 5,
                           cells[i].width - 10, cells[i].height - 10};
        SDL_Color color = palette[(size_t)(rand() % 5)];

        (void)SDL_SetRenderDrawColor(renderer, 10U, 10U, 10U, 255U);
        (void)SDL_RenderFillRect(renderer, &border);
        (void)SDL_SetRenderDrawColor(renderer, color.r, color.g, color.b, color.a);
        (void)SDL_RenderFillRect(renderer, &inside);
    }

    SDL_RenderPresent(renderer);
}

int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;
    SDL_Window *window;
    SDL_Renderer *renderer;
    SDL_Event event;
    int running = 1;

    (void)srand((unsigned int)time(NULL) ^ (unsigned int)SDL_GetPerformanceCounter());

    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return 1;
    }

    window = SDL_CreateWindow("Task 11 - Mondrian variation",
                              SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                              800, 600, SDL_WINDOW_SHOWN);
    if (window == NULL) {
        fprintf(stderr, "SDL_CreateWindow: %s\n", SDL_GetError());
        SDL_Quit();
        return 1;
    }

    renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_ACCELERATED);
    if (renderer == NULL) {
        renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    }
    if (renderer == NULL) {
        fprintf(stderr, "SDL_CreateRenderer: %s\n", SDL_GetError());
        SDL_DestroyWindow(window);
        SDL_Quit();
        return 1;
    }

    cell_count = 0;
    subdivide((Rectangle){40, 40, 720, 520}, 5);
    draw_composition(renderer);

    while (running) {
        while (SDL_PollEvent(&event) != 0) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                running = 0;
            } else if (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_SPACE) {
                cell_count = 0;
                subdivide((Rectangle){40, 40, 720, 520}, 5);
                draw_composition(renderer);
            }
        }
        SDL_Delay(10U);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
