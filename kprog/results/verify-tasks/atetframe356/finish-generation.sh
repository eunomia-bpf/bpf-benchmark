#!/bin/bash
R=/workspaces/kprog-raw/atetframe356
while [ ! -f "$R/generate.rc" ]; do sleep 2; done
if [ "$(cat "$R/generate.rc")" != 0 ]; then
    printf '%s\n' generation-failed > "$R/finish-generation.status"
    exit 0
fi
cd /var/tmp/kprog-worktrees/kprog-atetframe356 || exit 2
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/map-frame.py" < /dev/null) > "$R/map-frame.log" 2>&1
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/atetframe350/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o "$R/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o" > "$R/restored-bsame.txt" 2>&1 < /dev/null
printf '%s\n' finished > "$R/finish-generation.status"
