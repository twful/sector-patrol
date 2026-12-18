#include <SDL.h>
#include <stdbool.h>
#include <stdio.h>
#include "imgui_sdl.h"
#include "tiny_font.h"

int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;
    SDL_Window *window;
    SDL_Renderer *renderer;
    SDL_Event event;
    UiContext ui = {0};
    bool running = true;
    bool show_grid = true;
    bool reset_requested = false;
    bool mouse_down = false;
    bool mouse_pressed = false;
    bool mouse_released = false;
    int mouse_x = 0;
    int mouse_y = 0;
    float scale = 1.0F;

    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return 1;
    }

    window = SDL_CreateWindow("Task 14 - Mini IMGUI for SDL2",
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

    while (running) {
        mouse_pressed = false;
        mouse_released = false;

        while (SDL_PollEvent(&event) != 0) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                running = false;
            } else if (event.type == SDL_MOUSEMOTION) {
                mouse_x = event.motion.x;
                mouse_y = event.motion.y;
            } else if (event.type == SDL_MOUSEBUTTONDOWN &&
                       event.button.button == SDL_BUTTON_LEFT) {
                mouse_down = true;
                mouse_pressed = true;
                mouse_x = event.button.x;
                mouse_y = event.button.y;
            } else if (event.type == SDL_MOUSEBUTTONUP &&
                       event.button.button == SDL_BUTTON_LEFT) {
                mouse_down = false;
                mouse_released = true;
                mouse_x = event.button.x;
                mouse_y = event.button.y;
            }
        }

        (void)SDL_SetRenderDrawColor(renderer, 24U, 29U, 42U, 255U);
        (void)SDL_RenderClear(renderer);
        tiny_draw_text(renderer, 70, 55, "IMGUI DEMONSTRATION", 3,
                       (SDL_Color){245U, 245U, 245U, 255U});

        ui_begin(&ui, renderer, mouse_x, mouse_y,
                 mouse_down, mouse_pressed, mouse_released);
        ui_label(&ui, "IMMEDIATE MODE CONTROLS");

        if (ui_button(&ui, "RESET VALUE")) {
            reset_requested = true;
        }
        if (reset_requested) {
            scale = 1.0F;
            reset_requested = false;
        }

        ui_checkbox(&ui, "SHOW GRID", &show_grid);
        ui_slider(&ui, "SCALE", &scale, 0.5F, 2.0F);
        ui_end(&ui);

        if (show_grid) {
            int x;
            int y;
            (void)SDL_SetRenderDrawColor(renderer, 55U, 65U, 82U, 255U);
            for (x = 470; x <= 750; x += 28) {
                (void)SDL_RenderDrawLine(renderer, x, 130, x, 500);
            }
            for (y = 130; y <= 500; y += 28) {
                (void)SDL_RenderDrawLine(renderer, 470, y, 750, y);
            }
        }
        {
            SDL_Rect preview = {590 - (int)(35.0F * scale),
                                300 - (int)(35.0F * scale),
                                (int)(70.0F * scale),
                                (int)(70.0F * scale)};
            (void)SDL_SetRenderDrawColor(renderer, 225U, 85U, 75U, 255U);
            (void)SDL_RenderFillRect(renderer, &preview);
        }
        {
            char value_text[40];
            (void)snprintf(value_text, sizeof(value_text), "SCALE: %.2f", (double)scale);
            tiny_draw_text(renderer, 485, 535, value_text, 2,
                           (SDL_Color){245U, 245U, 245U, 255U});
        }

        SDL_RenderPresent(renderer);
        SDL_Delay(16U);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
