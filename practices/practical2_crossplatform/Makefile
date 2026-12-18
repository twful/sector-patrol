.DEFAULT_GOAL := all
CC = gcc
AR = ar
CFLAGS ?= -O2 -std=c99 -Wall -Wextra -Wpedantic
BUILD_DIR ?= build
LUA_SRC ?= vendor/lua-5.4.8/src
PYTHON ?= python3
LUA_NAMES := lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib lcorolib ldblib liolib lmathlib loadlib loslib lstrlib ltablib lutf8lib linit
LUA_OBJS := $(addprefix $(BUILD_DIR)/lua_obj/,$(addsuffix .o,$(LUA_NAMES)))
LUA_LIB := $(BUILD_DIR)/liblua.a
LUA_CFLAGS := -I$(LUA_SRC) -Iinclude
SDL_CFLAGS := $(shell pkg-config --cflags sdl2 2>/dev/null)
SDL_LIBS := $(shell pkg-config --libs sdl2 2>/dev/null)

ifeq ($(OS),Windows_NT)
EXE := .exe
NATIVE_FILE := $(BUILD_DIR)/native.dll
NATIVE_IMPORT := $(BUILD_DIR)/libnative.dll.a
NATIVE_EXPORT_FLAGS := -DNATIVE_BUILD -static-libgcc -Wl,--out-implib,$(NATIVE_IMPORT)
NATIVE_LINK := -L$(BUILD_DIR) -lnative
NATIVE_IMPORT_FLAGS := -DNATIVE_IMPORT
LUA_PLATFORM :=
LUA_SYSTEM := -lm
PIC :=
else
EXE :=
NATIVE_FILE := $(BUILD_DIR)/libnative.so
NATIVE_EXPORT_FLAGS := -DNATIVE_BUILD
NATIVE_LINK := -L$(BUILD_DIR) -Wl,-rpath,'$$ORIGIN' -lnative
NATIVE_IMPORT_FLAGS :=
LUA_PLATFORM := -DLUA_USE_POSIX -DLUA_USE_DLOPEN
LUA_SYSTEM := -lm -ldl
PIC := -fPIC
endif

.PHONY: all setup lua console graphics native check clean help lua-source sdl-check
all: console graphics native $(BUILD_DIR)/task12_lua$(EXE)

setup:
	bash setup_lua.sh

lua-source:
	@test -f "$(LUA_SRC)/lua.h" || { echo "Run: bash setup_lua.sh"; exit 1; }

$(BUILD_DIR) $(BUILD_DIR)/lua_obj:
	mkdir -p "$@"

$(BUILD_DIR)/lua_obj/%.o: $(LUA_SRC)/%.c | $(BUILD_DIR)/lua_obj
	$(CC) -O2 -std=gnu99 $(LUA_PLATFORM) -I$(LUA_SRC) -c "$<" -o "$@"

$(LUA_LIB): $(LUA_OBJS) | $(BUILD_DIR)
	$(AR) rcs "$@" $(LUA_OBJS)

lua: lua-source $(BUILD_DIR)/lua$(EXE)

$(BUILD_DIR)/lua$(EXE): $(LUA_SRC)/lua.c $(LUA_LIB)
	$(CC) -O2 -std=gnu99 $(LUA_PLATFORM) $(LUA_CFLAGS) "$<" $(LUA_LIB) $(LUA_SYSTEM) -o "$@"

console: lua $(BUILD_DIR)/task01_hello$(EXE) $(BUILD_DIR)/task02_discriminant$(EXE) $(BUILD_DIR)/lua_tasks$(EXE)

$(BUILD_DIR)/task01_hello$(EXE): src/task01_hello.c include/lua_helpers.h $(LUA_LIB)
	$(CC) $(CFLAGS) $(LUA_CFLAGS) "$<" $(LUA_LIB) $(LUA_SYSTEM) -o "$@"

$(BUILD_DIR)/task02_discriminant$(EXE): src/task02_discriminant.c include/lua_helpers.h $(LUA_LIB)
	$(CC) $(CFLAGS) $(LUA_CFLAGS) "$<" $(LUA_LIB) $(LUA_SYSTEM) -o "$@"

$(BUILD_DIR)/lua_tasks$(EXE): src/lua_bindings.c src/native.c include/native.h include/lua_helpers.h $(LUA_LIB)
	$(CC) $(CFLAGS) $(LUA_CFLAGS) src/lua_bindings.c src/native.c $(LUA_LIB) $(LUA_SYSTEM) -o "$@"

sdl-check:
	@pkg-config --exists sdl2 || { echo "SDL2 not found"; exit 1; }

graphics: lua-source $(BUILD_DIR)/sdl_lua_engine$(EXE)

$(BUILD_DIR)/sdl_lua_engine$(EXE): src/sdl_lua_engine.c include/lua_helpers.h $(LUA_LIB) | sdl-check
	$(CC) $(CFLAGS) $(LUA_CFLAGS) $(SDL_CFLAGS) "$<" $(LUA_LIB) $(LUA_SYSTEM) $(SDL_LIBS) -o "$@"

native: $(NATIVE_FILE)

$(NATIVE_FILE): src/native.c include/native.h | $(BUILD_DIR)
	$(CC) $(CFLAGS) $(PIC) -shared -Iinclude $(NATIVE_EXPORT_FLAGS) "$<" -o "$@" -lm

$(BUILD_DIR)/task12_lua$(EXE): src/lua_bindings.c include/native.h include/lua_helpers.h $(LUA_LIB) $(NATIVE_FILE)
	$(CC) $(CFLAGS) $(LUA_CFLAGS) $(NATIVE_IMPORT_FLAGS) "$<" $(LUA_LIB) $(NATIVE_LINK) $(LUA_SYSTEM) -o "$@"

check: console native $(BUILD_DIR)/task12_lua$(EXE)
	./$(BUILD_DIR)/lua$(EXE) -v
	./$(BUILD_DIR)/task01_hello$(EXE)
	./$(BUILD_DIR)/task02_discriminant$(EXE)
	./$(BUILD_DIR)/lua_tasks$(EXE) lua/task03_rnd.lua
	./$(BUILD_DIR)/lua_tasks$(EXE) lua/task04_hex.lua
	./$(BUILD_DIR)/lua_tasks$(EXE) lua/task05_sum.lua
	./$(BUILD_DIR)/lua_tasks$(EXE) lua/task06_utils.lua
	./$(BUILD_DIR)/lua_tasks$(EXE) lua/task07_files.lua
	./$(BUILD_DIR)/task12_lua$(EXE) lua/task12_native.lua
	PR2_BUILD_DIR="$(BUILD_DIR)" $(PYTHON) python/task10_rsqrt.py
	PR2_BUILD_DIR="$(BUILD_DIR)" $(PYTHON) python/task11_smooth.py
	PR2_BUILD_DIR="$(BUILD_DIR)" $(PYTHON) python/task12_native.py

clean:
	rm -rf "$(BUILD_DIR)"

help:
	@echo "bash setup_lua.sh  - download and verify official Lua source"
	@echo "make all           - build Lua, tasks 1-9, native library and task 12"
	@echo "make check         - console tests (1-7, 10-12; no windows)"
	@echo "make graphics      - build SDL2/Lua engine"
	@echo "make native        - build only C dynamic library"
