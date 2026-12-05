#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-xlsframe1
while [ ! -f /workspaces/kprog-raw/xlsframe2/generate.exit ]; do sleep 2; done
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/xlsframe1/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o /workspaces/kprog-raw/xlsframe2/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o > /workspaces/kprog-raw/xlsframe2/restored-bsame.txt 2>&1
(ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/xlsframe2/analyze.py)
echo $? > /workspaces/kprog-raw/xlsframe2/analysis.exit
