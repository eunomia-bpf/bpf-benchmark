#!/bin/bash
# Build the stock kernel's requested x86 test programs in one output directory.
set -euo pipefail
cd /workspaces/repository
base=/workspaces/.agent-state/kprog-ck
output=${OUTPUT:?OUTPUT is required}
install -d "$output" "$base/kernel-selftests-x86"
date -u +%FT%TZ > "$output/build-started"
trap 'status=$?; printf "%s\n" "$status" > "$output/build-exit-code"; date -u +%FT%TZ > "$output/build-finished"' EXIT
git rev-parse HEAD > "$output/source-commit"
git -C vendor/linux-framework rev-parse HEAD > "$output/kernel-commit"
clang_version=${SELFTEST_LLVM:-20}
"clang-$clang_version" --version > "$output/compiler-version.txt"
make -C vendor/linux-framework/tools/testing/selftests/bpf \
    OUTPUT="$base/kernel-selftests-x86" O="$base/build-x86" \
    VMLINUX_BTF="$base/build-x86/vmlinux" \
    CLANG="clang-$clang_version" LLVM_CONFIG="llvm-config-$clang_version" -j2 \
    -o "$base/kernel-selftests-x86/bpf_testmod.ko" \
    -o "$base/kernel-selftests-x86/bpf_test_no_cfi.ko" \
    -o "$base/kernel-selftests-x86/bpf_test_modorder_x.ko" \
    -o "$base/kernel-selftests-x86/bpf_test_modorder_y.ko" \
    -o "$base/kernel-selftests-x86/bpf_test_rqspinlock.ko" \
    "$base/kernel-selftests-x86/test_verifier" \
    "$base/kernel-selftests-x86/test_progs" \
    > "$output/build.log" 2>&1
