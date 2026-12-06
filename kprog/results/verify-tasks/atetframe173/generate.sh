#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe173 || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe173/retain_gen.py /var/tmp/kprog-worktrees/kprog-atetframe173/kprog/verify/gen.py /workspaces/kprog-raw/atetframe173/requests.tsv /workspaces/kprog-raw/atetframe173/gen /var/tmp/kprog-tmp/atetframe173/generate 1) < /dev/null
echo "$?" > /workspaces/kprog-raw/atetframe173/generate.rc
if [ "$(cat /workspaces/kprog-raw/atetframe173/generate.rc)" = 0 ]; then
  python3 /workspaces/kprog-raw/atetframe173/frame.py > /workspaces/kprog-raw/atetframe173/frame.log 2>&1 < /dev/null
  echo "$?" > /workspaces/kprog-raw/atetframe173/frame.rc
  python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/atetframe172/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o /workspaces/kprog-raw/atetframe173/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o > /workspaces/kprog-raw/atetframe173/comparison.txt 2>&1 < /dev/null
  echo "$?" > /workspaces/kprog-raw/atetframe173/comparison.rc
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop atetframe173 > /workspaces/kprog-raw/atetframe173/drop.log 2>&1 < /dev/null
echo "$?" > /workspaces/kprog-raw/atetframe173/pipeline.rc
