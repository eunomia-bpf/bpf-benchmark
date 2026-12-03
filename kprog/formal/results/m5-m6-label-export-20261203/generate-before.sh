#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-formal71
ulimit -v 6291456
ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 16-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/formal71/requests.tsv /workspaces/kprog-raw/formal71/before /var/tmp/kprog-tmp/formal71/before 2
rc=$?; echo $rc > /workspaces/kprog-raw/formal71/before.exit
