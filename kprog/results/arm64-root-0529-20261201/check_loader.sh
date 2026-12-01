#!/bin/bash
# Offline checks of the loader path and binaries of the 0529 root. Usage: check_loader.sh ROOT SRC_DIR
set -u
ROOT=$1; SRC=$2
L=$SRC/native-sim/libnativeloader/src/native_loader.cpp
echo "== load path of the ported loader: B stub, arm file, flag"
grep -n "arm_native_image\|kBpfFNativeImage\|B: r0 = 0\|load_stub_prog(" "$L" | head -20
echo "== references to verify-side machinery in the loader source (trusted, service, LTO, B generation): none expected"
grep -n -i "trusted\|kprog-service\|perf_context_lto\|lto\b\|b_cache\|post-b-cache\|generate_b\|verified" "$L" | head
echo "== kfunc / module BTF lookups removed: none expected"
grep -n "kfunc_btf\|module_btf\|find_kfunc\|BPF_PSEUDO_KINSN" "$L" | head
echo "== shim: references to verify side / trusted service"
grep -n -i "trusted\|post-b\|kprog" "$SRC/bpfopt/shim/shim_native_loader.h" "$SRC/bpfopt/shim/libbpfrejit_shim.c" | head
echo "== binaries"
for f in usr/local/lib/bpfrejit/libnative_loader.so usr/local/lib/bpfrejit/libbpfrejit_shim.so usr/local/bin/native-link; do
  echo "-- $f"; aarch64-linux-gnu-readelf -h "$ROOT/$f" | grep -E "Machine|Type"
  aarch64-linux-gnu-readelf -d "$ROOT/$f" | grep NEEDED
  aarch64-linux-gnu-readelf -V "$ROOT/$f" | grep -o "GLIBC_[0-9.]*\|GLIBCXX_[0-9.]*\|CXXABI_[0-9.]*" | sort -uV | tail -3
done
echo "-- glibc / libstdc++ of the root"
ls "$ROOT"/usr/lib/aarch64-linux-gnu/libc.so.6 "$ROOT"/usr/lib/aarch64-linux-gnu/libstdc++.so.6* "$ROOT"/usr/lib/aarch64-linux-gnu/libelf.so.1 "$ROOT"/usr/lib/aarch64-linux-gnu/libz.so.1 2>&1
strings "$ROOT"/usr/lib/aarch64-linux-gnu/libstdc++.so.6 | grep -o "GLIBCXX_3\.4\.[0-9]*" | sort -uV | tail -1
strings "$ROOT"/usr/lib/aarch64-linux-gnu/libc.so.6 | grep -o "GLIBC_2\.[0-9]*" | sort -uV | tail -1
echo "== module"
modinfo "$ROOT/artifacts/kinsn/bpf_arm64_native_lab.ko" | grep -E "vermagic|import_ns|depends|description"
modinfo "$ROOT/artifacts/lib/modules/"*/kernel/net/bridge/bridge.ko 2>/dev/null | grep vermagic | head -1
aarch64-linux-gnu-nm "$ROOT/artifacts/kinsn/bpf_arm64_native_lab.ko" | grep " U " | head -30
