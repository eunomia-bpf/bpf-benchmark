#!/bin/bash
# Build native-link of bd6fae74be (extracted by fetch.sh): the x86-64 host binary (proof mode, runs in the vendor/bpf
# build) and the aarch64 binary (kernel mode, runs in the guest as /usr/local/bin/native-link).
# Usage: build_native_link.sh SRC_DIR OUT_DIR
set -eu
export PATH=/usr/local/cargo/bin:$PATH RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu
SRC=$1/native-sim/x86/native_lab/native_link
OUT=$2
install -d "$OUT"
rustup target add aarch64-unknown-linux-gnu
taskset -c 12-19 cargo build --release --locked --manifest-path "$SRC/Cargo.toml" --target-dir "$OUT/host"
CARGO_TARGET_AARCH64_UNKNOWN_LINUX_GNU_LINKER=aarch64-linux-gnu-gcc \
  taskset -c 12-19 cargo build --release --locked --target aarch64-unknown-linux-gnu --manifest-path "$SRC/Cargo.toml" --target-dir "$OUT/arm64"
sha256sum "$OUT/host/release/native-link" "$OUT/arm64/aarch64-unknown-linux-gnu/release/native-link"
