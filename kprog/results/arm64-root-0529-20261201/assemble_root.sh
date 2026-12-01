#!/bin/bash
# Assemble the arm64 guest root of the 2026-05/06 benchmark path.
# Base: root h (.cache/qemu-arm64-root: Ubuntu runtime image content, upstream application binaries, kernel modules of the
# one kernel), copied with hard links (cp -al); every file that differs is replaced by removing the destination entry and
# creating a new file, so root h itself is never written. Replaced: the P objects/proofs/manifests, native-link, the loader,
# the shim, the native-lab module, the framework files, the guest init. Removed: the verify side of root h.
# Usage: assemble_root.sh SCRATCH DEST
set -eu
S=$1; DEST=$2
H=/workspaces/repository/.cache/qemu-arm64-root
SRC=$S/src
[ ! -e "$DEST" ] || { echo "$DEST exists" >&2; exit 1; }
cp -al "$H" "$DEST"
W=$DEST/workspaces/repository
# verify side of root h
rm -rf "$DEST/artifacts/user/post-b-cache" "$DEST/workspaces/.agent-state" "$W/kprog" "$W/vendor" "$W/kinsn"
# P: the stage of build_p.sh (compile, proof step, manifests of the 05-29/30 Makefile)
rm -rf "$DEST/artifacts/user/native-bpf"
install -d "$DEST/artifacts/user/native-bpf/arm64"
for a in bcc cilium katran otelcol-ebpf-profiler tetragon tracee; do
  cp -a "$SRC/vendor/build/native-bpf/arm64/stage/$a" "$DEST/artifacts/user/native-bpf/arm64/$a"
done
# native-link (aarch64, kernel mode), loader, shim
rm -f "$DEST/usr/local/bin/native-link" "$DEST/usr/local/lib/bpfrejit/libnative_loader.so" "$DEST/usr/local/lib/bpfrejit/libbpfrejit_shim.so"
install -m 0755 "$S/nl/arm64/aarch64-unknown-linux-gnu/release/native-link" "$DEST/usr/local/bin/native-link"
install -m 0755 "$S/loader/build/libnative_loader.so" "$DEST/usr/local/lib/bpfrejit/libnative_loader.so"
install -m 0755 "$S/shim/libbpfrejit_shim.so" "$DEST/usr/local/lib/bpfrejit/libbpfrejit_shim.so"
# native-lab module
rm -rf "$DEST/artifacts/kinsn"; install -d "$DEST/artifacts/kinsn"
install -m 0644 "$S/mod/build/bpf_arm64_native_lab.ko" "$DEST/artifacts/kinsn/bpf_arm64_native_lab.ko"
# framework (runtime image COPY set of bd6fae74be's runner-runtime.Dockerfile)
rm -rf "$W/runner/__init__.py" "$W/runner/config" "$W/runner/libs" "$W/runner/suites" "$W/runner/assets" "$W/runner/__pycache__"
cp -a "$SRC/runner/__init__.py" "$SRC/runner/config" "$SRC/runner/libs" "$SRC/runner/suites" "$SRC/runner/assets" "$W/runner/"
rm -rf "$W/corpus/__pycache__" "$W/corpus/driver.py" "$W/corpus/config" "$W/corpus/inputs"
cp -a "$SRC/corpus/driver.py" "$SRC/corpus/config" "$SRC/corpus/inputs" "$W/corpus/"
rm -rf "$W/micro/catalog.py" "$W/micro/driver.py" "$W/micro/config" "$W/micro/__pycache__"
cp -a "$SRC/micro/catalog.py" "$SRC/micro/driver.py" "$SRC/micro/config" "$W/micro/"
# guest init of bd6fae74be
rm -f "$DEST/qemu-init"; install -m 0755 "$SRC/runner/scripts/qemu-arm64-init" "$DEST/qemu-init"
echo "assembled $DEST"
