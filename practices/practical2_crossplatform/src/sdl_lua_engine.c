#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <SDL.h>
#include "lua_helpers.h"

static SDL_Window *window;
static SDL_Renderer *renderer;
static int running = 1;

static int color_channel(lua_State *L, int index)
{
    lua_Integer value = luaL_checkinteger(L, index);
    luaL_argcheck(L, value >= 0 && value <= 255, index, "color must be 0..255");
    return (int)value;
}

static void color(lua_State *L, int start)
{
    int r = color_channel(L, start);
    int g = color_channel(L, start + 1);
    int b = color_channel(L, start + 2);
    SDL_SetRenderDrawColor(renderer, (Uint8)r, (Uint8)g, (Uint8)b, 255);
}

static int l_clear(lua_State *L)
{
    color(L, 1);
    SDL_RenderClear(renderer);
    return 0;
}

static int l_rect(lua_State *L)
{
    SDL_Rect rect;
    for (int i = 1; i <= 4; ++i) {
        double v = luaL_checknumber(L, i);
        luaL_argcheck(L, isfinite(v) && v >= -1000000 && v <= 1000000, i, "invalid coordinate");
    }
    rect.x = (int)lua_tonumber(L, 1);
    rect.y = (int)lua_tonumber(L, 2);
    rect.w = (int)lua_tonumber(L, 3);
    rect.h = (int)lua_tonumber(L, 4);
    color(L, 5);
    SDL_RenderFillRect(renderer, &rect);
    return 0;
}

static int l_key(lua_State *L)
{
    SDL_Scancode code = SDL_GetScancodeFromName(luaL_checkstring(L, 1));
    int count;
    const Uint8 *keys = SDL_GetKeyboardState(&count);
    lua_pushboolean(L, code != SDL_SCANCODE_UNKNOWN && (int)code < count && keys[code]);
    return 1;
}

static int l_title(lua_State *L)
{
    SDL_SetWindowTitle(window, luaL_checkstring(L, 1));
    return 0;
}

static int l_quit(lua_State *L)
{
    (void)L;
    running = 0;
    return 0;
}

static int open_engine(lua_State *L)
{
    static const luaL_Reg api[] = {
        {"clear", l_clear}, {"rect", l_rect}, {"key", l_key},
        {"title", l_title}, {"quit", l_quit}, {NULL, NULL}
    };
    luaL_newlib(L, api);
    lua_pushinteger(L, 800);
    lua_setfield(L, -2, "width");
    lua_pushinteger(L, 600);
    lua_setfield(L, -2, "height");
    return 1;
}

static int callback(lua_State *L, const char *name, int has_arg, double dt, int required)
{
    lua_getglobal(L, name);
    if (lua_isnil(L, -1) && !required) {
        lua_pop(L, 1);
        return 0;
    }
    if (!lua_isfunction(L, -1)) {
        fprintf(stderr, "Missing or invalid callback: %s\n", name);
        lua_pop(L, 1);
        return 1;
    }
    if (has_arg) lua_pushnumber(L, dt);
    if (lua_pcall(L, has_arg, 0, 0) != LUA_OK) {
        fprintf(stderr, "%s: %s\n", name, lua_tostring(L, -1));
        lua_pop(L, 1);
        return 1;
    }
    return 0;
}

int main(int argc, char *argv[])
{
    if (argc != 2 && argc != 4) {
        fprintf(stderr, "Usage: %s script.lua [--frames N]\n", argv[0]);
        return 1;
    }
    long frame_limit = 0;
    if (argc == 4) {
        char *end;
        frame_limit = strtol(argv[3], &end, 10);
        if (strcmp(argv[2], "--frames") || !*argv[3] || *end || frame_limit <= 0) {
            fprintf(stderr, "Invalid frame limit\n");
            return 1;
        }
    }
    if (SDL_Init(SDL_INIT_VIDEO) != 0) {
        fprintf(stderr, "SDL_Init: %s\n", SDL_GetError());
        return 1;
    }
    window = SDL_CreateWindow("Lua / SDL2 engine", SDL_WINDOWPOS_CENTERED,
                              SDL_WINDOWPOS_CENTERED, 800, 600, SDL_WINDOW_SHOWN);
    if (!window) {
        fprintf(stderr, "SDL_CreateWindow: %s\n", SDL_GetError());
        SDL_Quit();
        return 1;
    }
    renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_ACCELERATED);
    if (!renderer) renderer = SDL_CreateRenderer(window, -1, SDL_RENDERER_SOFTWARE);
    if (!renderer) {
        fprintf(stderr, "SDL_CreateRenderer: %s\n", SDL_GetError());
        SDL_DestroyWindow(window);
        SDL_Quit();
        return 1;
    }
    lua_State *L = luaL_newstate();
    int result = 1;
    if (!L) goto cleanup;
    luaL_openlibs(L);
    luaL_requiref(L, "engine", open_engine, 1);
    lua_pop(L, 1);
    if (run_script(L, argv[1]) || callback(L, "init", 0, 0, 0)) goto cleanup;
    Uint32 previous = SDL_GetTicks();
    long frames = 0;
    result = 0;
    while (running) {
        Uint32 start = SDL_GetTicks();
        double dt = (start - previous) / 1000.0;
        previous = start;
        if (dt > 0.1) dt = 0.1;
        SDL_Event event;
        while (SDL_PollEvent(&event)) {
            if (event.type == SDL_QUIT) running = 0;
            if (event.type == SDL_KEYDOWN && event.key.keysym.sym == SDLK_ESCAPE) running = 0;
        }
        if (!running) break;
        if (callback(L, "update", 1, dt, 0) || callback(L, "draw", 0, 0, 1)) {
            result = 1;
            break;
        }
        SDL_RenderPresent(renderer);
        ++frames;
        if (frame_limit && frames >= frame_limit) break;
        Uint32 elapsed = SDL_GetTicks() - start;
        if (elapsed < 16) SDL_Delay(16 - elapsed);
    }
cleanup:
    if (L) lua_close(L);
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
    return result;
}
