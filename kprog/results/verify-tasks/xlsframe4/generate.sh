#!/bin/bash
r=/workspaces/kprog-raw/xlsframe4
cd /var/tmp/kprog-worktrees/kprog-xlsframe1 || exit 1
(ulimit -v 6291456; taskset -c 8-19 python3 "$r/generate-capture.py") > "$r/generate.log" 2>&1 < /dev/null
rc=$?; echo "$rc" > "$r/generate.exit"
[ "$rc" -eq 0 ] || exit "$rc"
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/xlsframe3/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o "$r/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o" > "$r/bsame.txt" 2>&1 < /dev/null
echo $? > "$r/bsame.exit"
