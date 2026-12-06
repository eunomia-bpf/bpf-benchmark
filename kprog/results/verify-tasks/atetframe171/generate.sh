#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-atetframe171 || exit 1
(ulimit -v 6291456; export ARCH=arm64 KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe171/retain_gen.py /var/tmp/kprog-worktrees/kprog-atetframe171/kprog/verify/gen.py /workspaces/kprog-raw/atetframe171/requests.tsv /workspaces/kprog-raw/atetframe171/gen /var/tmp/kprog-tmp/atetframe171/generate 1) < /dev/null
echo "$?" > /workspaces/kprog-raw/atetframe171/generate.rc
if [ "$(cat /workspaces/kprog-raw/atetframe171/generate.rc)" = 0 ]; then
  (ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe171/trace_frames.py) > /workspaces/kprog-raw/atetframe171/trace.log 2>&1 < /dev/null
  echo "$?" > /workspaces/kprog-raw/atetframe171/trace.rc
fi
if [ "$(cat /workspaces/kprog-raw/atetframe171/trace.rc 2>/dev/null)" = 0 ]; then
  (ulimit -v 6291456; taskset -c 8-19 python3 /workspaces/kprog-raw/atetframe171/trace_virtual.py) > /workspaces/kprog-raw/atetframe171/virtual.log 2>&1 < /dev/null
  echo "$?" > /workspaces/kprog-raw/atetframe171/virtual.rc
fi
if [ "$(cat /workspaces/kprog-raw/atetframe171/generate.rc)" = 0 ]; then
  (ulimit -v 6291456; python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/atetframe159/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o /workspaces/kprog-raw/atetframe171/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o) > /workspaces/kprog-raw/atetframe171/comparison.txt 2>&1 < /dev/null
  echo "$?" > /workspaces/kprog-raw/atetframe171/comparison.rc
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop atetframe171 > /workspaces/kprog-raw/atetframe171/drop.log 2>&1 < /dev/null
echo "$?" > /workspaces/kprog-raw/atetframe171/pipeline.rc
