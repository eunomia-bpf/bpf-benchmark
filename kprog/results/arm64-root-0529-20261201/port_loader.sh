#!/bin/bash
# Adapt native-sim/libnativeloader/src/native_loader.cpp of bd6fae74be to the one kernel: the kernel has no kinsn
# descriptors, so the loader (1) uploads the chunks, (2) writes the callee-saved mask to the module's "arm" file,
# (3) loads B = "r0 = 0; exit" (plus the tail-call site when P tail-calls) with BPF_F_NATIVE_IMAGE, and the module's armed
# image takes B's place in the JIT; the kfunc/module-BTF lookups are gone. These are the hunks 3aa496416b applied for
# x86 (kernel/bpf/core.c bpf_native_image_arm, syscall.c BPF_F_NATIVE_IMAGE), taken from its diff against 82ec89cb4
# (loader-native-image.patch); the Cilium and tracked-map hunks of that commit are not part of this port.
# Usage: port_loader.sh SRC_DIR
set -eu
cd "$1"
patch -p1 < "$(dirname "$(readlink -f "$0")")/loader-native-image.patch"
sed -i '/^constexpr const char \*kNativeStubBtfCache\(Path\|Version\) = /d' native-sim/libnativeloader/src/native_loader.cpp
