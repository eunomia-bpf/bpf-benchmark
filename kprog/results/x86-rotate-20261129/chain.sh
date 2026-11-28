#!/bin/bash
# Coordinator 2026-11-28T23:2xZ, item 4 of the re-plan (kprog/docs/todo.md section 0, block "协调者 2026-11-28T15:52Z 重新排",
# after the operator's "停掉所有的, 重新排"): one x86 run of the frozen entry with its defaults (rotate: 3 x 180 s per arm,
# stats off then on, all six apps, breadth first) on image 4ac11a36f634, after the six-app functional check passed on that
# same image (173e56b24, 22:44Z: every case 0, every app ok, native installs 14/25/99/288/169/1, native-load failures 0).
# The image carries f4c989f4c (inner-map identity across joins), the CO-RE header route (ea305714b..d9dc8863f),
# 9c45af5ce (written local globals in the app data maps) and 989b76dd6 (initializer-only globals folded).
# Locks in the lanes' order: timing exclusive first, then image shared (no image rebuild during the run), then batch.
R=/workspaces/repository
E=$R/kprog/perf/one-image
L=/workspaces/.agent-state/kprog-lanes/locks
D=/workspaces/kprog-raw/coordinator/x86-rotate-20261129
O=$D/chain.done
mkdir -p $D
exec 7>$L/timing 8>$L/image 9>$L/batch
flock -x 7; flock -s 8; flock -x 9
echo "start $(date -u +%FT%TZ) $(git -C $R rev-parse --short HEAD) image $(docker images --no-trunc --format '{{.ID}} {{.CreatedAt}}' bpf-benchmark/kprog:current 2>/dev/null)" > $O
s=$(date -u +%FT%TZ)
make -C $E rotate LOGS=$D > $D/rotate.out 2>&1; rc=$?
echo "rotate start $s end $(date -u +%FT%TZ) rc=$rc" >> $O
