#!/bin/bash
# Coordinator 2026-11-29T22:3xZ: one x86 run of the frozen entry with its defaults (rotate: 3 x 180 s per arm, stats off then on,
# all six apps, breadth first) on image 6e60b13603fd: the common loader symbol-cache publication fix 0b73fa47f, map-type
# update/delete symbols 350a52e23, the constant-key tail bounds fold e37d79a6a and branch relaxation 28eea096d. perf's frozen
# six-app check on this image ended 21:36:41Z with functional true (858ab183b). Locks: timing EX, image SH, batch EX.
R=/workspaces/repository
E=$R/kprog/perf/one-image
L=/workspaces/.agent-state/kprog-lanes/locks
C=/workspaces/.agent-state/kprog-lanes/COORDINATION.md
D=/workspaces/kprog-raw/coordinator/x86-rotate-20261129-6e60
O=$D/chain.done
mkdir -p $D
exec 7>$L/timing 8>$L/image 9>$L/batch
flock -x 7; flock -s 8; flock -x 9
img=$(docker images --no-trunc --format '{{.ID}}' bpf-benchmark/kprog:current 2>/dev/null)
case "$img" in
  sha256:6e60b13603fd*) ;;
  *) echo "skip $(date -u +%FT%TZ) image $img" > $O
     printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): the x86 rotate on 6e60b13603fd stopped before timing: kprog:current is ${img:7:12}." >> $C
     exit 0 ;;
esac
echo "start $(date -u +%FT%TZ) $(git -C $R rev-parse --short HEAD) image $img" > $O
printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): x86 rotate on 6e60b13603fd started (kprog/results/x86-rotate-20261129-6e60/chain.sh; timing EX, image SH, batch EX for about 5.5 h)." >> $C
s=$(date -u +%FT%TZ)
make -C $E rotate LOGS=$D > $D/rotate.out 2>&1; rc=$?
echo "rotate start $s end $(date -u +%FT%TZ) rc=$rc" >> $O
python3 $R/kprog/results/x86-rotate-20261129/summarize.py $D/progress.log > $D/summary.tsv 2> $D/summarize.stderr
printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): x86 rotate on 6e60b13603fd ended rc=$rc ($(grep -c 'rc=0' $D/progress.log) segments rc 0); summary in $D/summary.tsv. The timing, image and batch locks are free." >> $C
