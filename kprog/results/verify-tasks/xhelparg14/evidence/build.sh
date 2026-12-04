#!/bin/bash
set -eu
W=/var/tmp/kprog-worktrees/kprog-xhelparg14
R=/workspaces/kprog-raw/xhelparg14
P=/workspaces/kprog-raw/verify-separate-20261201/bin/verify-b
sha256sum "$P" > "$R/verify-b-before.sha256"
git -C "$W" rev-parse HEAD > "$R/verification-source-commit.txt"
taskset -c 8-19 g++ -std=gnu++20 -O2 -I"$W/kprog" -I/workspaces/repository/runner/build-llvmbpf/vendor/libbpf/prefix/include "$W/kprog/verify/verify_b.cpp" /workspaces/repository/runner/build-llvmbpf/native_loader/libnative_loader.a /workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a -lelf -lz -ldl -Wl,--wrap=bpf_prog_load -o /var/tmp/kprog-tmp/xhelparg14/verify-b
for mode in system prefix; do
  inc=(); [ "$mode" != prefix ] || inc=(-I/workspaces/repository/runner/build-llvmbpf/vendor/libbpf/prefix/include)
  taskset -c 8-19 g++ -std=gnu++20 -O2 "${inc[@]}" /workspaces/repository/kprog/results/verify-tasks/xhelparg13/evidence/options-check.cpp -o /var/tmp/kprog-tmp/xhelparg14/options-check
  /var/tmp/kprog-tmp/xhelparg14/options-check > "$R/options-check-$mode.txt" 2>&1
 done
cp /var/tmp/kprog-tmp/xhelparg14/verify-b "$P.new-xhelparg14"
mv "$P.new-xhelparg14" "$P"
sha256sum "$P" > "$R/verify-b-after.sha256"
sha256sum "$W/kprog/verify/verify_b.cpp" /workspaces/repository/runner/build-llvmbpf/native_loader/libnative_loader.a /workspaces/repository/runner/build-llvmbpf/vendor/libbpf/pic-obj/libbpf.a > "$R/build-inputs.sha256"
date -u > "$R/build.done"
