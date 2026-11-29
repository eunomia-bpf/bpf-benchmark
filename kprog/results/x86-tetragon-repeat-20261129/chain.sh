#!/bin/bash
# Coordinator 2026-11-29T16:2xZ: one Tetragon stats-on segment of the frozen entry on the same image d29537538491
# (rotate with ORDER=tetragon/observer STATS=1, every workload setting at the entry's defaults: 3 x 180 s).
# The d295 rotate gave Tetragon 0.738x per call (native 997.8 ns) while perf found the hot native bodies byte-equal to the
# 4ac11a36f634 era (kprog/results/x86-d295-tetragon-regression-20261129). A repeat on the same image tells a change in the
# image from run-to-run variation. Locks: timing EX, image SH (the image stays d29537538491 for the whole segment).
R=/workspaces/repository
E=$R/kprog/perf/one-image
L=/workspaces/.agent-state/kprog-lanes/locks
C=/workspaces/.agent-state/kprog-lanes/COORDINATION.md
D=/workspaces/kprog-raw/coordinator/x86-tetragon-repeat-20261129
O=$D/chain.done
mkdir -p $D
exec 7>$L/timing 8>$L/image
flock -x 7; flock -s 8
img=$(docker images --no-trunc --format '{{.ID}}' bpf-benchmark/kprog:current 2>/dev/null)
case "$img" in
  sha256:d29537538491*) ;;
  *) echo "skip $(date -u +%FT%TZ) image $img" > $O
     printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): the Tetragon repeat on d29537538491 stopped before timing: kprog:current is ${img:7:12}." >> $C
     exit 0 ;;
esac
echo "start $(date -u +%FT%TZ) $(git -C $R rev-parse --short HEAD) image $img" > $O
printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): Tetragon stats-on repeat on d29537538491 started (kprog/results/x86-tetragon-repeat-20261129/chain.sh; timing EX, image SH, about 26 minutes)." >> $C
make -C $E rotate ORDER=tetragon/observer STATS=1 LOGS=$D > $D/rotate.out 2>&1; rc=$?
echo "rotate end $(date -u +%FT%TZ) rc=$rc" >> $O
python3 $R/kprog/results/x86-rotate-20261129/summarize.py $D/progress.log > $D/summary.tsv 2> $D/summarize.stderr
pc=$(awk -F'\t' 'NR>1 && $2=="1"{print $9" ("$10" / "$11" ns)"}' $D/summary.tsv)
printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): Tetragon stats-on repeat on d29537538491 ended rc=$rc, per call $pc (the d295 rotate segment gave 0.738 (736.7 / 997.8 ns)). The timing lock is free." >> $C
