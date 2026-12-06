#!/bin/bash
set -eu
R=/workspaces/kprog-raw/atetframe79
while [ ! -f "$R/generate.rc" ]; do sleep 10; done
rc=$(cat "$R/generate.rc")
if [ "$rc" = 0 ]; then
 python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/atetframe63/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o "$R/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o" > "$R/retained-comparison.txt" 2>&1 < /dev/null
fi
bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh drop atetframe79 > "$R/drop.log" 2>&1 < /dev/null
printf '%s\n' "$rc" > "$R/completion.rc"
