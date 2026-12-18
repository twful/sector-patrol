CC ?= gcc
PYTHON ?= python
NODE ?= node
WASM_COMPILER ?= auto
CFLAGS ?= -O2 -std=c99 -Wall -Wextra -Wpedantic
CPPFLAGS += -Ibuild
COMMON = src/vm.c src/game.c
TERM = src/terminal_shared.c
HEADERS = src/vm.h src/game.h src/terminal_shared.h
ifeq ($(OS),Windows_NT)
EXE = .exe
LIB = build/game.dll
SHARED_FLAGS = -shared
else
EXE =
LIB = build/libgame.so
SHARED_FLAGS = -shared -fPIC
endif
NATIVE = build/sector_patrol$(EXE)

.PHONY: all native bytecode web test test-native test-web test-web-rebuild linux32 architectures clean
all: native
native: $(NATIVE)
bytecode: build/logic.bin build/logic_code.h

# One assembler invocation produces both files.
build/logic.bin build/logic_code.h &: logic/game.asm tools/assemble.py
	$(PYTHON) tools/assemble.py logic/game.asm build/logic.bin --header build/logic_code.h

$(NATIVE): $(COMMON) $(TERM) src/terminal.c $(HEADERS) build/logic_code.h
	$(CC) $(CPPFLAGS) $(CFLAGS) $(COMMON) $(TERM) src/terminal.c -o $@

$(LIB): $(COMMON) $(HEADERS) build/logic_code.h
	$(CC) $(CPPFLAGS) $(CFLAGS) $(SHARED_FLAGS) $(COMMON) -o $@

linux32: build/sector_patrol32

build/sector_patrol32: $(COMMON) $(TERM) src/linux32.c src/start32.S $(HEADERS) build/logic_code.h
	$(CC) -m32 $(CPPFLAGS) -Os -std=c99 -Wall -Wextra -Wpedantic -ffreestanding -fno-builtin -fno-stack-protector -fno-pic -fno-pie -nostdlib -static -no-pie $(COMMON) $(TERM) src/linux32.c src/start32.S -o $@

architectures: native linux32
	$(PYTHON) tests/check_architectures.py build/sector_patrol build/sector_patrol32

build/vm.wasm: src/vm.c tools/compile_wasm.py
	$(PYTHON) tools/compile_wasm.py --compiler $(WASM_COMPILER) --output $@

web: build/web/index.html

build/web/index.html: build/vm.wasm build/logic.bin web/index.template.html tools/embed_web.py
	$(PYTHON) tools/embed_web.py --wasm build/vm.wasm --code build/logic.bin --output $@

build/model_traces.json: tests/model.py build/logic.bin
	$(PYTHON) tests/model.py $@

test: test-native test-web

test-native: $(NATIVE) $(LIB)
	$(PYTHON) -m unittest tests.test_game -v

test-web: build/logic.bin build/model_traces.json
	$(NODE) tests/test_wasm.js web/vm.wasm build/logic.bin build/model_traces.json
	$(NODE) tests/test_page.js

test-web-rebuild: web build/model_traces.json
	$(NODE) tests/test_wasm.js build/vm.wasm build/logic.bin build/model_traces.json
	$(NODE) tests/test_page.js build/web/index.html

clean:
	$(PYTHON) -c "import shutil; shutil.rmtree('build', ignore_errors=True)"
