#!/bin/bash
# Coordinator 2026-11-29T10:2xZ: one x86 run of the frozen entry with its defaults (rotate: 3 x 180 s per arm, stats off then
# on, all six apps, breadth first) on image d29537538491, which carries efda1c107 (map binding by full identity and shape; the
# truncated-name binding of Tetragon's string_prefix_maps_heap). It starts only after perf's six-app check on the same image
# (PID 2161493, kprog/results/core-header-route-20261128/x86-check-map-identity-20261129-controller.json) has ended with
# functional_pass true for that image; otherwise it records why and exits without timing.
R=/workspaces/repository
E=$R/kprog/perf/one-image
C=$R/kprog/results/core-header-route-20261128/x86-check-map-identity-20261129-controller.json
L=/workspaces/.agent-state/kprog-lanes/locks
D=/workspaces/kprog-raw/coordinator/x86-rotate-20261129-d295
O=$D/chain.done
mkdir -p $D
while kill -0 2161493 2>/dev/null; do sleep 60; done
ok=$(python3 -c "
import json,sys
d=json.load(open('$C'))
img=d.get('image','')
print('yes' if d.get('functional_pass') is True and img.startswith('sha256:d29537538491') else 'no:%s:%s:%s' % (d.get('status'), d.get('functional_pass'), img[:19]))")
if [ "$ok" != yes ]; then
  echo "skip $(date -u +%FT%TZ) check result $ok" > $O
  printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): the x86 rotate chain on d29537538491 stopped before timing: six-app check result $ok." >> /workspaces/.agent-state/kprog-lanes/COORDINATION.md
  exit 0
fi
exec 7>$L/timing 8>$L/image 9>$L/batch
flock -x 7; flock -s 8; flock -x 9
echo "start $(date -u +%FT%TZ) $(git -C $R rev-parse --short HEAD) image $(docker images --no-trunc --format '{{.ID}} {{.CreatedAt}}' bpf-benchmark/kprog:current 2>/dev/null)" > $O
printf '%s\n' "- COORDINATOR $(date -u +%FT%H:%MZ): x86 rotate on d29537538491 started after the six-app check passed (kprog/results/x86-rotate-20261129-d295/chain.sh; timing EX, image SH, batch EX for about 5.5 h)." >> /workspaces/.agent-state/kprog-lanes/COORDINATION.md
s=$(date -u +%FT%TZ)
make -C $E rotate LOGS=$D > $D/rotate.out 2>&1; rc=$?
echo "rotate start $s end $(date -u +%FT%TZ) rc=$rc" >> $O
