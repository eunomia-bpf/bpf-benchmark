#!/bin/bash
R=/workspaces/kprog-raw/atetframe358
while [ ! -f "$R/generate.rc" ]; do sleep 10; done
if [ "$(cat "$R/generate.rc")" != 0 ]; then printf 'generation failed\n' > "$R/finish-generation.status"; exit 0; fi
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/map-frame.py" < /dev/null) > "$R/map-frame.log" 2>&1
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py /workspaces/kprog-raw/atetframe350/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o "$R/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/trusted_arm64.bpf.o" > "$R/restored-bsame.txt" 2>&1 < /dev/null
python3 "$R/analyze-mapped.py" > "$R/analyze-mapped.log" 2>&1 < /dev/null
printf 'finished\n' > "$R/finish-generation.status"
