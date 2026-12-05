#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-aframe104
(ulimit -v 6291456; ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/aframe54/requests.tsv /workspaces/kprog-raw/aframe104/gen-alias /var/tmp/kprog-tmp/aframe104-alias 1 < /dev/null)
rc=$?;echo "$rc" > /workspaces/kprog-raw/aframe104/generation-alias.rc
if [ "$rc" = 0 ]; then
 python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/aframe102/gen-compose/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o /workspaces/kprog-raw/aframe104/gen-alias/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY/trusted_arm64.bpf.o > /workspaces/kprog-raw/aframe104/bsame.txt 2>&1
fi
