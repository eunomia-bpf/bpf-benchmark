#!/bin/bash
set -e
W=/var/tmp/kprog-worktrees/kprog-atetframe48
R=/workspaces/kprog-raw/atetframe48
S=/var/tmp/kprog-tmp/atetframe48
mkdir -p "$S" "$R/mir"
cd "$W"
set +e
(ulimit -v 6291456; export ARCH=arm64 CLANG=/workspaces/kprog-raw/atetframe48/capture-clang.py KERNEL_BTF=/workspaces/kprog-raw/verify-arm64-20261202/inputs/arm64-kernel-btf.bin; taskset -c 8-19 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/packed/gen" "$S/packed" 1 < /dev/null)
rc=$?
echo "$rc" > "$R/generation.rc"
[ "$rc" = 0 ] || exit "$rc"
set -e
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/prepare_ext.py" < /dev/null)
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/map_ext.py" < /dev/null)
python3 "$R/frame.py" "$R/BZEDvA.map-ext.bpf.o" > "$R/chain-measurements.jsonl" < /dev/null
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/atetframe40/ext/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o "$R/BZEDvA.map-ext.bpf.o" > "$R/BZEDvA.retained-comparison.txt" < /dev/null
printf '0\n' > "$R/candidate.rc"
