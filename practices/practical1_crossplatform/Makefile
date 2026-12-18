CC ?= gcc
CLANG ?= clang
CPPFLAGS ?= -Iinclude
CFLAGS ?= -std=c99 -Wall -Wextra -Wpedantic -O2
LDFLAGS ?=

BUILD_DIR := build
SRC_DIR := src

SDL2_CFLAGS := $(shell pkg-config --cflags sdl2 2>/dev/null)
SDL2_LIBS := $(shell pkg-config --libs sdl2 2>/dev/null)

CORE_PROGRAMS := \
	$(BUILD_DIR)/task01_endianness \
	$(BUILD_DIR)/task02_portable_file \
	$(BUILD_DIR)/task03_offsets

POSIX_PROGRAMS := $(BUILD_DIR)/task08_ls

GRAPHICS_PROGRAMS := \
	$(BUILD_DIR)/task10_black_square \
	$(BUILD_DIR)/task11_mondrian \
	$(BUILD_DIR)/task12_snow \
	$(BUILD_DIR)/task13_sdl_gui \
	$(BUILD_DIR)/task14_imgui_demo

.PHONY: all core posix linux graphics sdl-check offsets-packed \
	cppcheck cppcheck-core cppcheck-posix cppcheck-graphics \
	clang-analyze clang-analyze-posix clang-analyze-graphics analyze \
	valgrind-demo asan-demo clean help

# Default target is deliberately limited to portable C exercises.
# POSIX and SDL2 exercises are separate because their dependencies differ.
all: core

core: $(CORE_PROGRAMS)

posix: $(POSIX_PROGRAMS)

linux: core posix

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(BUILD_DIR)/task01_endianness: $(SRC_DIR)/task01_endianness.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(LDFLAGS) $< -o $@

$(BUILD_DIR)/task02_portable_file: $(SRC_DIR)/task02_portable_file.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(LDFLAGS) $< -o $@

$(BUILD_DIR)/task03_offsets: $(SRC_DIR)/task03_offsets.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(LDFLAGS) $< -o $@

$(BUILD_DIR)/task08_ls: $(SRC_DIR)/task08_ls.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(LDFLAGS) $< -o $@

offsets-packed: | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) -fpack-struct=1 $(SRC_DIR)/task03_offsets.c -o $(BUILD_DIR)/task03_offsets_packed
	./$(BUILD_DIR)/task03_offsets_packed

sdl-check:
	@pkg-config --exists sdl2 2>/dev/null || { echo "SDL2 development package not found. Install SDL2 and pkg-config first."; exit 1; }

graphics: sdl-check
	$(MAKE) $(GRAPHICS_PROGRAMS)

$(BUILD_DIR)/task10_black_square: $(SRC_DIR)/task10_black_square.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(SDL2_CFLAGS) $(LDFLAGS) $< -o $@ $(SDL2_LIBS)

$(BUILD_DIR)/task11_mondrian: $(SRC_DIR)/task11_mondrian.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(SDL2_CFLAGS) $(LDFLAGS) $< -o $@ $(SDL2_LIBS)

$(BUILD_DIR)/task12_snow: $(SRC_DIR)/task12_snow.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(SDL2_CFLAGS) $(LDFLAGS) $< -o $@ $(SDL2_LIBS)

$(BUILD_DIR)/task13_sdl_gui: $(SRC_DIR)/task13_sdl_gui.c include/tiny_font.h | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(SDL2_CFLAGS) $(LDFLAGS) $< -o $@ $(SDL2_LIBS)

$(BUILD_DIR)/task14_imgui_demo: $(SRC_DIR)/task14_imgui_demo.c $(SRC_DIR)/imgui_sdl.c include/imgui_sdl.h include/tiny_font.h | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) $(CFLAGS) $(SDL2_CFLAGS) $(LDFLAGS) $(SRC_DIR)/task14_imgui_demo.c $(SRC_DIR)/imgui_sdl.c -o $@ $(SDL2_LIBS)

# Cppcheck is split by platform/dependency group; `make cppcheck` runs all groups.
CPPCHECK_FLAGS := -q --std=c99 --enable=all --inconclusive --suppress=missingIncludeSystem

cppcheck-core:
	@command -v cppcheck >/dev/null 2>&1 || { echo "cppcheck is not installed."; exit 1; }
	cppcheck $(CPPCHECK_FLAGS) -I include $(SRC_DIR)/task01_endianness.c $(SRC_DIR)/task02_portable_file.c $(SRC_DIR)/task03_offsets.c

cppcheck-posix:
	@command -v cppcheck >/dev/null 2>&1 || { echo "cppcheck is not installed."; exit 1; }
	cppcheck $(CPPCHECK_FLAGS) -I include $(SRC_DIR)/task08_ls.c

cppcheck-graphics:
	@command -v cppcheck >/dev/null 2>&1 || { echo "cppcheck is not installed."; exit 1; }
	cppcheck $(CPPCHECK_FLAGS) -I include $(SDL2_CFLAGS) $(SRC_DIR)/task10_black_square.c $(SRC_DIR)/task11_mondrian.c $(SRC_DIR)/task12_snow.c $(SRC_DIR)/task13_sdl_gui.c $(SRC_DIR)/imgui_sdl.c $(SRC_DIR)/task14_imgui_demo.c

cppcheck: cppcheck-core cppcheck-posix cppcheck-graphics

# Clang Static Analyzer for portable C and POSIX code.
clang-analyze:
	@command -v $(CLANG) >/dev/null 2>&1 || { echo "Clang is not installed."; exit 1; }
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SRC_DIR)/task01_endianness.c
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SRC_DIR)/task02_portable_file.c
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SRC_DIR)/task03_offsets.c

clang-analyze-posix:
	@command -v $(CLANG) >/dev/null 2>&1 || { echo "Clang is not installed."; exit 1; }
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SRC_DIR)/task08_ls.c

clang-analyze-graphics: sdl-check
	@command -v $(CLANG) >/dev/null 2>&1 || { echo "Clang is not installed."; exit 1; }
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SDL2_CFLAGS) $(SRC_DIR)/task10_black_square.c
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SDL2_CFLAGS) $(SRC_DIR)/task11_mondrian.c
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SDL2_CFLAGS) $(SRC_DIR)/task12_snow.c
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SDL2_CFLAGS) $(SRC_DIR)/task13_sdl_gui.c
	$(CLANG) --analyze $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic $(SDL2_CFLAGS) $(SRC_DIR)/task14_imgui_demo.c $(SRC_DIR)/imgui_sdl.c

analyze: cppcheck clang-analyze clang-analyze-posix clang-analyze-graphics

$(BUILD_DIR)/task07_valgrind_demo: $(SRC_DIR)/task07_valgrind_demo.c | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic -O0 -g $< -o $@

valgrind-demo: $(BUILD_DIR)/task07_valgrind_demo
	@command -v valgrind >/dev/null 2>&1 || { echo "Valgrind is not installed. Run this target in Linux/WSL2 with Valgrind installed."; exit 1; }
	valgrind --leak-check=full --track-origins=yes ./$(BUILD_DIR)/task07_valgrind_demo

# Optional alternative if Valgrind is unavailable (GCC/Clang with ASan).
asan-demo: | $(BUILD_DIR)
	$(CC) $(CPPFLAGS) -std=c99 -Wall -Wextra -Wpedantic -O0 -g -fsanitize=address $(SRC_DIR)/task07_valgrind_demo.c -o $(BUILD_DIR)/task07_asan_demo
	./$(BUILD_DIR)/task07_asan_demo

clean:
	rm -rf $(BUILD_DIR) *.plist data.bin

help:
	@echo "make                 - build portable C tasks 1-3"
	@echo "make posix           - build POSIX ls tasks 8-9 (Linux/WSL2)"
	@echo "make linux           - build tasks 1-3 and 8-9 (Linux/WSL2)"
	@echo "make graphics        - build SDL2 tasks 10-14"
	@echo "make offsets-packed  - show how structure packing changes offsets"
	@echo "make cppcheck        - run Cppcheck on all correct task sources"
	@echo "make clang-analyze   - run Clang Static Analyzer on tasks 1-3"
	@echo "make analyze         - run both static analyzers on all supported sources"
	@echo "make valgrind-demo   - run the intentional memory-error demonstration"
	@echo "make asan-demo       - optional AddressSanitizer alternative"
	@echo "make clean           - remove generated files"
