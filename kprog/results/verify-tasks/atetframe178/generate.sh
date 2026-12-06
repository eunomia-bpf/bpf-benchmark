#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe178 || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe178/retain_gen.py /var/tmp/kprog-worktrees/kprog-atetframe178/kprog/verify/gen.py /workspaces/kprog-raw/atetframe178/requests.tsv /workspaces/kprog-raw/atetframe178/gen /var/tmp/kprog-tmp/atetframe178/generate-selected 1) < /dev/null
echo "$?" > /workspaces/kprog-raw/atetframe178/generate.rc
if [ "$(cat /workspaces/kprog-raw/atetframe178/generate.rc)" = 0 ]; then
  python3 /workspaces/kprog-raw/atetframe178/frame.py > /workspaces/kprog-raw/atetframe178/frame.log 2>&1 < /dev/null
  echo "$?" > /workspaces/kprog-raw/atetframe178/frame.rc
  python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/atetframe176/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o /workspaces/kprog-raw/atetframe178/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o > /workspaces/kprog-raw/atetframe178/comparison.txt 2>&1 < /dev/null
  echo "$?" > /workspaces/kprog-raw/atetframe178/comparison.rc
fi
echo 0 > /workspaces/kprog-raw/atetframe178/pipeline.rc
bash /workspaces/kprog-raw/atetframe178/diagnose.sh < /dev/null
echo "$?" > /workspaces/kprog-raw/atetframe178/complete.rc
