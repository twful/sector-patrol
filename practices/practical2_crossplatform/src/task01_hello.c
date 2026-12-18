#include <stdio.h>
#include "lua_helpers.h"

int main(void)
{
    lua_State *L = luaL_newstate();
    if (!L) return 1;
    luaL_openlibs(L);
    /* The greeting is executed by Lua, not printed by C. */
    int result = luaL_dostring(L, "print('Hello from Lua!')");
    if (result != LUA_OK) fprintf(stderr, "%s\n", lua_tostring(L, -1));
    lua_close(L);
    return result == LUA_OK ? 0 : 1;
}
