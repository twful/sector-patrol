#ifndef IMGUI_SDL_H
#define IMGUI_SDL_H

#include <SDL.h>
#include <stdbool.h>

typedef struct UiContext {
    SDL_Renderer *renderer;
    int mouse_x;
    int mouse_y;
    bool mouse_down;
    bool mouse_pressed;
    bool mouse_released;
    int active_id;
    int hot_id;
    int next_id;
    int cursor_x;
    int cursor_y;
    int width;
} UiContext;

void ui_begin(UiContext *ui, SDL_Renderer *renderer,
              int mouse_x, int mouse_y,
              bool mouse_down, bool mouse_pressed, bool mouse_released);
bool ui_button(UiContext *ui, const char *label);
void ui_label(UiContext *ui, const char *label);
void ui_checkbox(UiContext *ui, const char *label, bool *value);
void ui_slider(UiContext *ui, const char *label, float *value,
               float minimum, float maximum);
void ui_end(UiContext *ui);

#endif
