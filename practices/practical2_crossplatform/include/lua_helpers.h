#ifndef LUA_HELPERS_H
#define LUA_HELPERS_H
#include <stdio.h>
#include <lua.h>
#include <lauxlib.h>
#include <lualib.h>
static inline int run_script(lua_State *L, const char *path)
{
    if (luaL_dofile(L, path) != LUA_OK) {
        const char *message = lua_tostring(L, -1);
        fprintf(stderr, "%s\n", message ? message : "Lua error");
        lua_pop(L, 1);
        return 1;
    }
    return 0;
}
#endif
