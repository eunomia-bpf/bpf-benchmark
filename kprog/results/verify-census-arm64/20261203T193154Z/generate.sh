#!/bin/bash
cd /workspaces/repository
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin
export PYTHONDONTWRITEBYTECODE=1
ulimit -v 2800000
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/acensus2/acensus22/requests.tsv /workspaces/kprog-raw/acensus2/acensus22/gen /var/tmp/kprog-tmp/acensus22 3
printf '%s\n' "$?" > /workspaces/kprog-raw/acensus2/acensus22/generate.rc
