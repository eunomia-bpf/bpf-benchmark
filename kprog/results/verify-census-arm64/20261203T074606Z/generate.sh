#!/bin/bash
cd /workspaces/repository
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/acensus15/requests.tsv /workspaces/kprog-raw/acensus15/gen /var/tmp/kprog-tmp/acensus15 2 < /dev/null
printf '%s\n' "$?" > /workspaces/kprog-raw/acensus15/generate.rc
