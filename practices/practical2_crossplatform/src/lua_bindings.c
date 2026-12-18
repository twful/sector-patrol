#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <inttypes.h>
#include <string.h>
#include <errno.h>
#include <dirent.h>
#include <sys/stat.h>
#include "native.h"
#include "lua_helpers.h"

static int l_seed(lua_State *L)
{
    lua_Integer seed = luaL_checkinteger(L, 1);
    luaL_argcheck(L, seed >= 0 && (lua_Unsigned)seed <= UINT32_MAX, 1, "expected uint32 seed");
    rnd_seed((uint32_t)seed);
    return 0;
}

static int l_rnd(lua_State *L)
{
    lua_pushinteger(L, (lua_Integer)rnd());
    return 1;
}

/* Python-style lower-case hexadecimal, including negative values. */
static int l_hex(lua_State *L)
{
    lua_Integer value = luaL_checkinteger(L, 1);
    lua_Unsigned magnitude = (lua_Unsigned)value;
    char buffer[40];
    if (value < 0) magnitude = (lua_Unsigned)0 - magnitude;
    (void)snprintf(buffer, sizeof buffer, "%s0x%" PRIxMAX,
                   value < 0 ? "-" : "", (uintmax_t)magnitude);
    lua_pushstring(L, buffer);
    return 1;
}

/* Lua equivalent of Python sum(iterable, start=0): a dense array
   or a zero-argument iterator, with an optional initial value. */
static int l_native_sum(lua_State *L)
{
    double total = luaL_optnumber(L, 2, 0.0);
    if (lua_istable(L, 1)) {
        lua_Integer n = luaL_len(L, 1);
        /* Lua-managed temporary storage, also safe on Lua errors. */
        if (n < 0 || (lua_Unsigned)n > SIZE_MAX / sizeof(double)) {
            return luaL_error(L, "array too large");
        }
        double *values = lua_newuserdatauv(L, (size_t)n * sizeof(double), 0);
        for (lua_Integer i = 1; i <= n; ++i) {
            lua_geti(L, 1, i);
            luaL_checktype(L, -1, LUA_TNUMBER);
            values[i - 1] = lua_tonumber(L, -1);
            lua_pop(L, 1);
        }
        total += sum(values, (size_t)n);
    } else {
        luaL_checktype(L, 1, LUA_TFUNCTION);
        for (;;) {
            lua_pushvalue(L, 1);
            lua_call(L, 0, 1);
            if (lua_isnil(L, -1)) { lua_pop(L, 1); break; }
            luaL_checktype(L, -1, LUA_TNUMBER);
            double value = lua_tonumber(L, -1);
            total += sum(&value, 1);
            lua_pop(L, 1);
        }
    }
    lua_pushnumber(L, total);
    return 1;
}

/* Preserve Lua integer arithmetic where possible for tasks 5 and 6.
   Lua integers have a fixed width (unlike arbitrary precision Python ints). */
static int l_sum(lua_State *L)
{
    lua_settop(L, 2);
    if (lua_isnil(L, 2)) {
        lua_pushinteger(L, 0);
    } else {
        luaL_checktype(L, 2, LUA_TNUMBER);
        lua_pushvalue(L, 2);
    }
    if (lua_istable(L, 1)) {
        lua_Integer n = luaL_len(L, 1);
        for (lua_Integer i = 1; i <= n; ++i) {
            lua_geti(L, 1, i);
            luaL_checktype(L, -1, LUA_TNUMBER);
            lua_arith(L, LUA_OPADD);
        }
    } else {
        luaL_checktype(L, 1, LUA_TFUNCTION);
        for (;;) {
            lua_pushvalue(L, 1);
            lua_call(L, 0, 1);
            if (lua_isnil(L, -1)) { lua_pop(L, 1); break; }
            luaL_checktype(L, -1, LUA_TNUMBER);
            lua_arith(L, LUA_OPADD);
        }
    }
    return 1;
}

static int l_rsqrt(lua_State *L)
{
    lua_pushnumber(L, rsqrt((float)luaL_checknumber(L, 1)));
    return 1;
}

static int l_smooth(lua_State *L)
{
    luaL_checktype(L, 1, LUA_TTABLE);
    double alpha = luaL_checknumber(L, 2);
    lua_Integer n = luaL_len(L, 1);
    if (n < 0 || (lua_Unsigned)n > SIZE_MAX / (2 * sizeof(double))) {
        return luaL_error(L, "array too large");
    }
    double *storage = lua_newuserdatauv(L, (size_t)n * 2 * sizeof(double), 0);
    double *out = storage + n;
    for (lua_Integer i = 1; i <= n; ++i) {
        lua_geti(L, 1, i);
        luaL_checktype(L, -1, LUA_TNUMBER);
        storage[i - 1] = lua_tonumber(L, -1);
        lua_pop(L, 1);
    }
    if (smooth(storage, out, (size_t)n, alpha)) return luaL_error(L, "alpha must be between 0 and 1");
    lua_createtable(L, n > 1000000 ? 0 : (int)n, 0);
    for (lua_Integer i = 1; i <= n; ++i) {
        lua_pushnumber(L, out[i - 1]);
        lua_seti(L, -2, i);
    }
    return 1;
}

static const luaL_Reg utils[] = {
    {"rnd", l_rnd}, {"seed", l_seed}, {"hex", l_hex}, {"sum", l_sum}, {NULL, NULL}
};

static int open_utils(lua_State *L)
{
    luaL_newlib(L, utils);
    return 1;
}

static int open_nativeutils(lua_State *L)
{
    static const luaL_Reg funcs[] = {
        {"rnd", l_rnd}, {"seed", l_seed}, {"sum", l_native_sum},
        {"rsqrt", l_rsqrt}, {"smooth", l_smooth}, {NULL, NULL}
    };
    luaL_newlib(L, funcs);
    return 1;
}

typedef struct {
    DIR *dir;
    char path[];
} Directory;

static int dir_close(lua_State *L)
{
    Directory *d = luaL_checkudata(L, 1, "pr2.directory");
    if (d->dir) { closedir(d->dir); d->dir = NULL; }
    return 0;
}

static int next_file(lua_State *L)
{
    Directory *d = lua_touserdata(L, lua_upvalueindex(1));
    struct dirent *entry;
    if (!d || !d->dir) return 0;
    for (;;) {
        errno = 0;
        entry = readdir(d->dir);
        if (!entry) {
            int failure = errno;
            closedir(d->dir);
            d->dir = NULL;
            if (failure) return luaL_error(L, "readdir: %s", strerror(failure));
            return 0;
        }
        if (!strcmp(entry->d_name, ".") || !strcmp(entry->d_name, "..")) continue;
        lua_pushfstring(L, "%s/%s", d->path, entry->d_name);
        const char *path = lua_tostring(L, -1);
        struct stat info;
        int result = stat(path, &info);
        lua_pop(L, 1);
        if (result == 0 && S_ISREG(info.st_mode)) {
            lua_pushstring(L, entry->d_name);
            return 1;
        }
    }
}

static int l_files(lua_State *L)
{
    size_t n;
    const char *path = luaL_checklstring(L, 1, &n);
    if (strlen(path) != n) return luaL_error(L, "invalid path");
    if (n > SIZE_MAX - sizeof(Directory) - 1) return luaL_error(L, "path too long");
    Directory *d = lua_newuserdatauv(L, sizeof(*d) + n + 1, 0);
    d->dir = NULL;
    memcpy(d->path, path, n + 1);
    if (luaL_newmetatable(L, "pr2.directory")) {
        lua_pushcfunction(L, dir_close);
        lua_setfield(L, -2, "__gc");
    }
    lua_setmetatable(L, -2);
    d->dir = opendir(path);
    if (!d->dir) return luaL_error(L, "cannot open %s: %s", path, strerror(errno));
    lua_pushcclosure(L, next_file, 1);
    return 1;
}

int main(int argc, char **argv)
{
    if (argc < 2) {
        fprintf(stderr, "Usage: %s script.lua [arguments]\n", argv[0]);
        return 1;
    }
    lua_State *L = luaL_newstate();
    if (!L) return 1;
    luaL_openlibs(L);
    lua_register(L, "rnd", l_rnd);
    lua_register(L, "seed", l_seed);
    lua_register(L, "hex", l_hex);
    lua_register(L, "sum", l_sum);
    lua_register(L, "files", l_files);
    /* A built-in Lua module, available with require('utils'). */
    luaL_requiref(L, "utils", open_utils, 0);
    lua_pop(L, 1);
    luaL_requiref(L, "nativeutils", open_nativeutils, 0);
    lua_pop(L, 1);
    lua_createtable(L, argc - 2, 0);
    for (int i = 1; i < argc; ++i) {
        lua_pushstring(L, argv[i]);
        lua_seti(L, -2, i - 1);
    }
    lua_setglobal(L, "arg");
    int result = run_script(L, argv[1]);
    lua_close(L);
    return result;
}
