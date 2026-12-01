#!/bin/bash
# Build libnative_loader.so (arm64) from the ported native-sim/libnativeloader of bd6fae74be, with the recipe of runner/mk/build.mk
# host-runner-arm64 (libbpf static PIC with the cross compiler, cmake cross file settings, strip). libbpf is the submodule
# commit bd6fae74be records (6ddc03d4fe), taken with git archive into the scratch directory.
# Usage: build_loader.sh SRC_DIR OUT_DIR
set -eu
SRC=$1; OUT=$2
R=/workspaces/repository
SYSROOT=$R/.cache/aarch64-sysroot
rm -rf "$OUT"; install -d "$OUT/libbpf-src" "$OUT/libbpf"
git -C $R/vendor/libbpf archive 6ddc03d4fe0535ac0fb6c8525db31ac88a018ddd | tar -x -C "$OUT/libbpf-src"
make -C "$OUT/libbpf-src/src" -j8 BUILD_STATIC_ONLY=1 CC=aarch64-linux-gnu-gcc LD=aarch64-linux-gnu-ld AR=aarch64-linux-gnu-ar \
  CFLAGS="-O2 -fPIC -Werror -Wall -std=gnu89" OBJDIR="$OUT/libbpf/pic-obj" DESTDIR= PREFIX="$OUT/libbpf/prefix" \
  "$OUT/libbpf/pic-obj/libbpf.a" install_headers
# the repository root the CMake file expects: vendor/libbpf is that submodule commit
install -d "$OUT/repo/vendor"; ln -s "$OUT/libbpf-src" "$OUT/repo/vendor/libbpf"
# kernel_offsets.h of the one kernel (the file in the runtime image's /artifacts/kernel)
install -d "$OUT/offsets"; cp $R/micro/programs/build-arm64/kernel_offsets.h "$OUT/offsets/"
PKG_CONFIG_LIBDIR="$SYSROOT/usr/lib/aarch64-linux-gnu/pkgconfig:$SYSROOT/usr/share/pkgconfig" PKG_CONFIG_SYSROOT_DIR="$SYSROOT" \
cmake -S "$SRC/native-sim/libnativeloader" -B "$OUT/build" -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_C_COMPILER=aarch64-linux-gnu-gcc -DCMAKE_CXX_COMPILER=aarch64-linux-gnu-g++ \
  -DNATIVE_LOADER_REPO_ROOT="$OUT/repo" -DNATIVE_LOADER_LIBBPF_PREFIX="$OUT/libbpf/prefix" \
  -DNATIVE_LOADER_LIBBPF_LIBRARY="$OUT/libbpf/pic-obj/libbpf.a" -DNATIVE_LOADER_KERNEL_OFFSETS_INCLUDE="$OUT/offsets" \
  -DCMAKE_SYSTEM_NAME=Linux -DCMAKE_SYSTEM_PROCESSOR=aarch64 \
  -DCMAKE_FIND_ROOT_PATH="$SYSROOT;/usr/aarch64-linux-gnu" -DCMAKE_FIND_ROOT_PATH_MODE_PROGRAM=NEVER \
  -DCMAKE_FIND_ROOT_PATH_MODE_LIBRARY=BOTH -DCMAKE_FIND_ROOT_PATH_MODE_INCLUDE=BOTH -DCMAKE_FIND_ROOT_PATH_MODE_PACKAGE=BOTH \
  -DCMAKE_EXE_LINKER_FLAGS="-L$SYSROOT/usr/lib/aarch64-linux-gnu -Wl,-rpath-link,$SYSROOT/usr/lib/aarch64-linux-gnu"
cmake --build "$OUT/build" --target native_loader_shared -j8
aarch64-linux-gnu-strip --strip-unneeded "$OUT/build/libnative_loader.so"
sha256sum "$OUT/build/libnative_loader.so"
