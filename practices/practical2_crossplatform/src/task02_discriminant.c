#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "lua_helpers.h"

int main(int argc, char **argv)
{
    double coefficients[3] = {1, -3, 2};
    if (argc != 1 && argc != 4) {
        fprintf(stderr, "Usage: %s [a b c]\n", argv[0]);
        return 1;
    }
    for (int i = 1; i < argc; ++i) {
        char *end;
        coefficients[i - 1] = strtod(argv[i], &end);
        if (end == argv[i] || *end || !isfinite(coefficients[i - 1])) {
            fprintf(stderr, "Invalid coefficient: %s\n", argv[i]);
            return 1;
        }
    }
    lua_State *L = luaL_newstate();
    if (!L) return 1;
    /* D = b*b - 4*a*c; every arithmetic operation is performed
       by Lua C API on values stored on its stack. No Lua source. */
    lua_pushnumber(L, coefficients[1]);
    lua_pushvalue(L, -1);
    lua_arith(L, LUA_OPMUL);
    lua_pushnumber(L, 4);
    lua_pushnumber(L, coefficients[0]);
    lua_arith(L, LUA_OPMUL);
    lua_pushnumber(L, coefficients[2]);
    lua_arith(L, LUA_OPMUL);
    lua_arith(L, LUA_OPSUB);
    printf("a = %g, b = %g, c = %g\n", coefficients[0], coefficients[1], coefficients[2]);
    printf("D = %g\n", (double)lua_tonumber(L, -1));
    lua_close(L);
    return 0;
}
