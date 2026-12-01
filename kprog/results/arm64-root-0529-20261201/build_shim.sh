#!/bin/bash
# Build libbpfrejit_shim.so (arm64) from bpfopt/shim of bd6fae74be with runner/mk/build.mk's host-shim-arm64 recipe.
# Usage: build_shim.sh SRC_DIR OUT_DIR
set -eu
SRC=$1; OUT=$2
rm -rf "$OUT"; install -d "$OUT"
make -C "$SRC/bpfopt/shim" CC=aarch64-linux-gnu-gcc SHIM_SO="$OUT/libbpfrejit_shim.so" "$OUT/libbpfrejit_shim.so"
sha256sum "$OUT/libbpfrejit_shim.so"
