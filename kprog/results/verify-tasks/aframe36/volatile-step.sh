#!/bin/bash
set -eu
while kill -0 $(cat /workspaces/kprog-raw/aframe36/generation.pid) 2>/dev/null; do sleep 3; done
cd /var/tmp/kprog-worktrees/kprog-aframe35
python3 - <<'PY'
from pathlib import Path
p=Path('kprog/verifier_range_shaping.h');s=p.read_text();old='#define ARM64_SIM_L_STACK_POINTER_DECLARE(I) ARM64_SIM_STACK_POINTER_TYPE(I) ARM64_SIM_L_STACK_POINTER_NAME(I);';new='#define ARM64_SIM_L_STACK_POINTER_DECLARE(I) volatile ARM64_SIM_STACK_POINTER_TYPE(I) ARM64_SIM_L_STACK_POINTER_NAME(I);';assert s.count(old)==1;p.write_text(s.replace(old,new))
PY
git status --short --branch
git add -- kprog/verifier_range_shaping.h
git diff --cached --stat
git commit -m 'Retain volatile storage for width-sized arm64 auxiliary cells' -m 'Design: ? C ??? ISA ??????. Keep the complete observed cell width and existing live read sets while retaining explicit volatile stores for both scalar widths. The recovered ordinary-local candidate refuses post-Rs1pDZ at the processing limit; this allocation change preserves architectural bytes and native input.'
git rev-parse HEAD > /workspaces/kprog-raw/aframe36/volatile-commit.txt
export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin PYTHONDONTWRITEBYTECODE=1
ulimit -v 16777216
exec taskset -c 8-19 python3 -u kprog/verify/gen.py /workspaces/kprog-raw/aframe32/scalar32.tsv /workspaces/kprog-raw/aframe36/gen-volatile /var/tmp/kprog-tmp/aframe36/volatile 1 < /dev/null
