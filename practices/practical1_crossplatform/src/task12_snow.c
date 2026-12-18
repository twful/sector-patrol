#include <SDL.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <time.h>

#define WINDOW_WIDTH 800
#define WINDOW_HEIGHT 600
#define CELL_SIZE 5
#define GRID_WIDTH (WINDOW_WIDTH / CELL_SIZE)
#define GRID_HEIGHT (WINDOW_HEIGHT / CELL_SIZE)

static void update_snow(unsigned char *grid)
{
    int y;
    int x;

    /* Bottom-to-top update: a flake cannot move twice in one frame. */
    for (y = GRID_HEIGHT - 2; y >= 0; --y) {
        for (x = 0; x < GRID_WIDTH; ++x) {
            size_t current = (size_t)y * (size_t)GRID_WIDTH + (size_t)x;
            size_t below = (size_t)(y + 1) * (size_t)GRID_WIDTH + (size_t)x;

            if (grid[current] == 0U) {
                continue;
            }

            if (grid[below] == 0U) {
                grid[below] = 1U;
                grid[current] = 0U;
            } else {
                int direction = (rand() % 2 == 0) ? -1 : 1;
                int side_x = x + direction;
                int other_x = x - direction;
                int moved = 0;

                if (side_x >= 0 && side_x < GRID_WIDTH) {
                    size_t diagonal = (size_t)(y + 1) * (size_t)GRID_WIDTH + (size_t)side_x;
                    if (grid[diagonal] == 0U) {
                        grid[diagonal] = 1U;
                        grid[current] = 0U;
                        moved = 1;
                    }
                }
                if (!moved && other_x >= 0 && other_x < GRID_WIDTH) {
                    size_t diagonal = (size_t)(y + 1) * (size_t)GRID_WIDTH + (size_t)other_x;
                    if (grid[diagonal] == 0U) {
                        grid[diagonal] = 1U;
                        grid[current] = 0U;
                    }
                }
            }
        }
    }

    /* A few new flakes enter the automaton from the top row. */
    for (x = 0; x < 5; ++x) {
        int spawn_x = rand() % GRID_WIDTH;
        grid[(size_t)spawn_x] = 1U;
    }
}

static void draw_snow(SDL_Renderer *renderer, const unsigned char *grid)
{
    int y;
    int x;

    (void)SDL_SetRenderDrawColor(renderer, 12U, 20U, 38U, 255U);
    (void)SDL_RenderClear(renderer);
    (void)SDL_SetRenderDrawColor(renderer, 235U, 242U, 255U, 255U);

    for (y = 0; y < GRID_HEIGHT; ++y) {
        for (x = 0; x < GRID_WIDTH; ++x) {
            size_t index = (size_t)y * (size_t)GRID_WIDTH + (size_t)x;
            if (grid[index] != 0U) {
                SDL_Rect flake = {x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE};
                (void)SDL_RenderFillRect(renderer, &flake);
            }
        }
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
    unsigned char *grid;
    int running = 1;

    (void)srand((unsigned int)time(NULL));
    grid = (unsigned char *)calloc((size_t)GRID_WIDTH * (size_t)GRID_HEIGHT,
                                   sizeof(*grid));
    if (grid == NULL) {
        fprintf(stderr, "Cannot allocate snow grid.\n");
        return 1;
    }

    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        free(grid);
        return 1;
    }

    window = SDL_CreateWindow("Task 12 - Snow cellular automaton",
                              SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
                              WINDOW_WIDTH, WINDOW_HEIGHT, SDL_WINDOW_SHOWN);
    if (window == NULL) {
        fprintf(stderr, "SDL_CreateWindow: %s\n", SDL_GetError());
        SDL_Quit();
        free(grid);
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
        free(grid);
        return 1;
    }

    while (running) {
        while (SDL_PollEvent(&event) != 0) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                running = 0;
            } else if (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_r) {
                (void)memset(grid, 0, (size_t)GRID_WIDTH * (size_t)GRID_HEIGHT);
            }
        }

        update_snow(grid);
        draw_snow(renderer, grid);
        SDL_Delay(30U);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    free(grid);
    return 0;
}
