#include "imgui_sdl.h"
#include "tiny_font.h"

static int point_inside(int x, int y, const SDL_Rect *rectangle)
{
    return x >= rectangle->x && x < rectangle->x + rectangle->w &&
           y >= rectangle->y && y < rectangle->y + rectangle->h;
}

static void draw_panel(UiContext *ui, const SDL_Rect *rectangle,
                       SDL_Color color)
{
    (void)SDL_SetRenderDrawColor(ui->renderer, color.r, color.g, color.b, color.a);
    (void)SDL_RenderFillRect(ui->renderer, rectangle);
}

void ui_begin(UiContext *ui, SDL_Renderer *renderer,
              int mouse_x, int mouse_y,
              bool mouse_down, bool mouse_pressed, bool mouse_released)
{
    ui->renderer = renderer;
    ui->mouse_x = mouse_x;
    ui->mouse_y = mouse_y;
    ui->mouse_down = mouse_down;
    ui->mouse_pressed = mouse_pressed;
    ui->mouse_released = mouse_released;
    ui->hot_id = 0;
    ui->next_id = 1;
    ui->cursor_x = 70;
    ui->cursor_y = 125;
    ui->width = 300;
}

bool ui_button(UiContext *ui, const char *label)
{
    int id = ui->next_id++;
    SDL_Rect rectangle = {ui->cursor_x, ui->cursor_y, ui->width, 42};
    int hovered = point_inside(ui->mouse_x, ui->mouse_y, &rectangle);
    int clicked = 0;

    if (hovered != 0) {
        ui->hot_id = id;
    }
    if (hovered != 0 && ui->mouse_pressed) {
        ui->active_id = id;
    }
    if (hovered != 0 && ui->mouse_released && ui->active_id == id) {
        clicked = 1;
    }

    if (ui->active_id == id) {
        draw_panel(ui, &rectangle, (SDL_Color){45U, 105U, 165U, 255U});
    } else if (hovered != 0) {
        draw_panel(ui, &rectangle, (SDL_Color){65U, 125U, 185U, 255U});
    } else {
        draw_panel(ui, &rectangle, (SDL_Color){45U, 75U, 115U, 255U});
    }
    tiny_draw_text(ui->renderer, rectangle.x + 14, rectangle.y + 13,
                   label, 2, (SDL_Color){255U, 255U, 255U, 255U});
    ui->cursor_y += 58;
    return clicked != 0;
}

void ui_label(UiContext *ui, const char *label)
{
    tiny_draw_text(ui->renderer, ui->cursor_x, ui->cursor_y,
                   label, 2, (SDL_Color){235U, 235U, 235U, 255U});
    ui->cursor_y += 34;
}

void ui_checkbox(UiContext *ui, const char *label, bool *value)
{
    int id = ui->next_id++;
    SDL_Rect box = {ui->cursor_x, ui->cursor_y, 22, 22};
    SDL_Rect hitbox = {ui->cursor_x, ui->cursor_y, ui->width, 28};
    int hovered = point_inside(ui->mouse_x, ui->mouse_y, &hitbox);

    if (hovered != 0) {
        ui->hot_id = id;
    }
    if (hovered != 0 && ui->mouse_pressed) {
        ui->active_id = id;
    }
    if (hovered != 0 && ui->mouse_released && ui->active_id == id) {
        *value = !*value;
    }

    (void)SDL_SetRenderDrawColor(ui->renderer, 230U, 230U, 230U, 255U);
    (void)SDL_RenderDrawRect(ui->renderer, &box);
    if (*value) {
        SDL_Rect mark = {box.x + 5, box.y + 5, 12, 12};
        draw_panel(ui, &mark, (SDL_Color){75U, 190U, 125U, 255U});
    }
    tiny_draw_text(ui->renderer, ui->cursor_x + 34, ui->cursor_y + 4,
                   label, 2, (SDL_Color){235U, 235U, 235U, 255U});
    ui->cursor_y += 42;
}

void ui_slider(UiContext *ui, const char *label, float *value,
               float minimum, float maximum)
{
    int id = ui->next_id++;
    SDL_Rect track = {ui->cursor_x, ui->cursor_y + 22, ui->width, 10};
    SDL_Rect hitbox = {ui->cursor_x, ui->cursor_y + 12, ui->width, 30};
    float normalized;
    int hovered = point_inside(ui->mouse_x, ui->mouse_y, &hitbox);

    if (maximum <= minimum) {
        return;
    }

    if (hovered != 0) {
        ui->hot_id = id;
    }
    if (hovered != 0 && ui->mouse_pressed) {
        ui->active_id = id;
    }
    if (ui->active_id == id && ui->mouse_down) {
        int relative = ui->mouse_x - track.x;
        if (relative < 0) relative = 0;
        if (relative > track.w) relative = track.w;
        *value = minimum + (maximum - minimum) * (float)relative / (float)track.w;
    }

    normalized = (*value - minimum) / (maximum - minimum);
    if (normalized < 0.0F) normalized = 0.0F;
    if (normalized > 1.0F) normalized = 1.0F;

    tiny_draw_text(ui->renderer, ui->cursor_x, ui->cursor_y,
                   label, 2, (SDL_Color){235U, 235U, 235U, 255U});
    draw_panel(ui, &track, (SDL_Color){65U, 75U, 95U, 255U});
    {
        SDL_Rect fill = {track.x, track.y, (int)((float)track.w * normalized), track.h};
        SDL_Rect knob = {track.x + (int)((float)track.w * normalized) - 6,
                         track.y - 5, 12, 20};
        draw_panel(ui, &fill, (SDL_Color){70U, 165U, 225U, 255U});
        draw_panel(ui, &knob, (SDL_Color){225U, 235U, 245U, 255U});
    }
    ui->cursor_y += 55;
}

void ui_end(UiContext *ui)
{
    if (ui->mouse_released) {
        ui->active_id = 0;
    }
}
