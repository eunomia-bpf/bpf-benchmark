#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-atetcopy14
export C_INCLUDE_PATH=/workspaces/repository/vendor/libbpf/src:/workspaces/repository/vendor/libbpf/include/uapi
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
git rev-parse HEAD > /workspaces/kprog-raw/atetcopy/continuation14/base-commit.txt
git log -1 --format=%H -- kprog/verify > /workspaces/kprog-raw/atetcopy/continuation14/verify-tool-commit.txt
sha256sum kprog/arm64/arm64_sim_local_bpf.h kprog/arm64/micro-prog/generate_micro_sim_proofs.py kprog/verify/gen.py kprog/verify/verify_guest.py > /workspaces/kprog-raw/atetcopy/continuation14/source-start.sha256
taskset -c 18-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/atetcopy/continuation14/requests.tsv /workspaces/kprog-raw/atetcopy/continuation14/gen /var/tmp/kprog-tmp/atetcopy14 1
sha256sum -c /workspaces/kprog-raw/atetcopy/continuation14/source-start.sha256 > /workspaces/kprog-raw/atetcopy/continuation14/source-end.txt
echo 0 > /workspaces/kprog-raw/atetcopy/continuation14/generate.status
