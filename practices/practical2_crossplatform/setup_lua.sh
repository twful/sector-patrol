#!/usr/bin/env bash
# Download the official, pinned Lua sources and verify their integrity.
set -euo pipefail
cd "$(dirname "$0")"
version=5.4.8
archive="lua-$version.tar.gz"
hash=4f18ddae154e793e46eeab727c59ef1c0c0c2b744e7b94219710d76f530629ae
mkdir -p vendor
if [[ -f "vendor/lua-$version/src/lua.h" ]]; then
    echo "Lua $version sources already exist."
    exit 0
fi
if [[ -f "$archive" ]]; then cp "$archive" "vendor/$archive"; fi
if [[ ! -f "vendor/$archive" ]]; then
    url="https://www.lua.org/ftp/$archive"
    if command -v curl >/dev/null 2>&1; then
        curl --fail --location --retry 2 --connect-timeout 15 --max-time 180 "$url" -o "vendor/$archive.tmp"
    elif command -v wget >/dev/null 2>&1; then
        wget "$url" -O "vendor/$archive.tmp"
    else
        echo "Download $url into the project folder and retry." >&2
        exit 1
    fi
    mv "vendor/$archive.tmp" "vendor/$archive"
fi
printf '%s  %s\n' "$hash" "vendor/$archive" | sha256sum -c -
tar -xzf "vendor/$archive" -C vendor
echo "Lua $version: ready to compile."
