#include <SDL.h>
#include <stdio.h>
#include "tiny_font.h"

static int point_inside(int x, int y, const SDL_Rect *rectangle)
{
    return x >= rectangle->x && x < rectangle->x + rectangle->w &&
           y >= rectangle->y && y < rectangle->y + rectangle->h;
}

static void draw_button(SDL_Renderer *renderer, const SDL_Rect *rectangle,
                        int hovered, const char *label)
{
    SDL_Color text_color = {255U, 255U, 255U, 255U};

    if (hovered) {
        (void)SDL_SetRenderDrawColor(renderer, 65U, 105U, 170U, 255U);
    } else {
        (void)SDL_SetRenderDrawColor(renderer, 42U, 72U, 120U, 255U);
    }
    (void)SDL_RenderFillRect(renderer, rectangle);
    (void)SDL_SetRenderDrawColor(renderer, 220U, 230U, 245U, 255U);
    (void)SDL_RenderDrawRect(renderer, rectangle);
    tiny_draw_text(renderer, rectangle->x + 18, rectangle->y + 13,
                   label, 2, text_color);
}

int main(int argc, char **argv)
{
    (void)argc;
    (void)argv;
    SDL_Window *window;
    SDL_Renderer *renderer;
    SDL_Event event;
    int running = 1;
    int music_enabled = 1;
    int volume = 65;
    int dragging_slider = 0;
    int game_started = 0;
    int mouse_x = 0;
    int mouse_y = 0;
    const SDL_Rect start_button = {280, 190, 240, 52};
    const SDL_Rect exit_button = {280, 265, 240, 52};
    const SDL_Rect checkbox = {300, 360, 24, 24};
    const SDL_Rect slider = {300, 430, 200, 12};

    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return 1;
    }

    window = SDL_CreateWindow("Task 13 - SDL2 interface elements",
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
        while (SDL_PollEvent(&event) != 0) {
            if (event.type == SDL_QUIT ||
                (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE)) {
                running = 0;
            } else if (event.type == SDL_MOUSEMOTION) {
                mouse_x = event.motion.x;
                mouse_y = event.motion.y;
                if (dragging_slider != 0) {
                    int relative = mouse_x - slider.x;
                    if (relative < 0) relative = 0;
                    if (relative > slider.w) relative = slider.w;
                    volume = relative * 100 / slider.w;
                }
            } else if (event.type == SDL_MOUSEBUTTONDOWN &&
                       event.button.button == SDL_BUTTON_LEFT) {
                mouse_x = event.button.x;
                mouse_y = event.button.y;
                if (point_inside(mouse_x, mouse_y, &start_button)) {
                    game_started = 1;
                } else if (point_inside(mouse_x, mouse_y, &exit_button)) {
                    running = 0;
                } else if (point_inside(mouse_x, mouse_y, &checkbox)) {
                    music_enabled = !music_enabled;
                } else if (mouse_x >= slider.x && mouse_x <= slider.x + slider.w &&
                           mouse_y >= slider.y - 10 && mouse_y <= slider.y + 22) {
                    dragging_slider = 1;
                    {
                        int relative = mouse_x - slider.x;
                        if (relative < 0) relative = 0;
                        if (relative > slider.w) relative = slider.w;
                        volume = relative * 100 / slider.w;
                    }
                }
            } else if (event.type == SDL_MOUSEBUTTONUP &&
                       event.button.button == SDL_BUTTON_LEFT) {
                dragging_slider = 0;
            }
        }

        (void)SDL_SetRenderDrawColor(renderer, 22U, 27U, 39U, 255U);
        (void)SDL_RenderClear(renderer);
        tiny_draw_text(renderer, 286, 100, "SDL2 MENU", 4,
                       (SDL_Color){245U, 245U, 245U, 255U});

        draw_button(renderer, &start_button,
                    point_inside(mouse_x, mouse_y, &start_button), "START");
        draw_button(renderer, &exit_button,
                    point_inside(mouse_x, mouse_y, &exit_button), "EXIT");

        (void)SDL_SetRenderDrawColor(renderer, 230U, 230U, 230U, 255U);
        (void)SDL_RenderDrawRect(renderer, &checkbox);
        if (music_enabled != 0) {
            SDL_Rect check = {checkbox.x + 5, checkbox.y + 5, 14, 14};
            (void)SDL_SetRenderDrawColor(renderer, 80U, 190U, 125U, 255U);
            (void)SDL_RenderFillRect(renderer, &check);
        }
        tiny_draw_text(renderer, 340, 364, "MUSIC", 2,
                       (SDL_Color){240U, 240U, 240U, 255U});

        (void)SDL_SetRenderDrawColor(renderer, 70U, 80U, 100U, 255U);
        (void)SDL_RenderFillRect(renderer, &slider);
        {
            SDL_Rect filled = {slider.x, slider.y, slider.w * volume / 100, slider.h};
            SDL_Rect knob = {slider.x + slider.w * volume / 100 - 6,
                             slider.y - 6, 12, 24};
            (void)SDL_SetRenderDrawColor(renderer, 70U, 165U, 225U, 255U);
            (void)SDL_RenderFillRect(renderer, &filled);
            (void)SDL_RenderFillRect(renderer, &knob);
        }
        {
            char volume_text[32];
            (void)snprintf(volume_text, sizeof(volume_text), "VOLUME: %d", volume);
            tiny_draw_text(renderer, 530, 425, volume_text, 2,
                           (SDL_Color){240U, 240U, 240U, 255U});
        }
        if (game_started != 0) {
            tiny_draw_text(renderer, 280, 520, "START BUTTON PRESSED", 2,
                           (SDL_Color){120U, 220U, 160U, 255U});
        }

        SDL_RenderPresent(renderer);
        SDL_Delay(16U);
    }

    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return 0;
}
