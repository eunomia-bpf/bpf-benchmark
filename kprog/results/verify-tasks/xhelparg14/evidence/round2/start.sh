#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xhelparg14
W=/var/tmp/kprog-worktrees/kprog-xhelparg14
while [ ! -e "$R/rest-generation.done" ]; do sleep 5; done
cd "$W"
sed -i 's/static __attribute__((always_inline)) inline __u64 x86_sim_bpf_copy_bytes(/static __attribute__((noinline)) __u64 x86_sim_bpf_copy_bytes(/' kprog/formal/c/VerifierLoopShaping.h
git diff HEAD -- kprog/formal/c/VerifierLoopShaping.h > "$R/round2/candidate.patch"
g++ -std=gnu++20 -O2 -I"$W/kprog" "$W/kprog/results/verify-tasks/xhelparg14/evidence/copy-model.cpp" -o /var/tmp/kprog-tmp/xhelparg14/copy-model
/var/tmp/kprog-tmp/xhelparg14/copy-model > "$R/round2/model.txt"
(ulimit -v 6000000; taskset -c 8-19 python3 kprog/verify/gen.py "$R/core.tsv" "$R/round2/gen" /var/tmp/kprog-tmp/xhelparg14/round2 2) > "$R/round2/generation.log" 2>&1
GEN_DIR="$R/round2/gen" python3 "$R/compare.py" "$R/core.tsv" round2 < /dev/null
REQ="$R/round2-changed.tsv" MEM=3G VCPUS=2 CPUS=8-19 bash "$W/kprog/verify/run_guest.sh" 1 "$R/round2/gen" "$R/round2/verdicts" > "$R/round2/guest.log" 2>&1
date -u > "$R/round2/done"
