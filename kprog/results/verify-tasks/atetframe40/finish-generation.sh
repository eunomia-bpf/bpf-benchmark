#!/bin/bash
set -eu
R=/workspaces/kprog-raw/atetframe40
while [ ! -f "$R/generation.rc" ]; do sleep 5; done
[ "$(cat "$R/generation.rc")" = 0 ] || exit 1
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/prepare_ext.py" < /dev/null)
(ulimit -v 6291456; taskset -c 8-19 python3 "$R/map_ext.py" < /dev/null)
python3 "$R/frame.py" "$R"/*.bpf.o > "$R/chain-measurements.jsonl" < /dev/null
for req in BZEDvA JJoagQ; do
 prior="/workspaces/kprog-raw/atetframe38/ext/gen/arm64_qemu_corpus_19700101_000003_665543-post-$req/trusted_arm64.bpf.o"
 python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/bsame.py "$prior" "$R/$req.map-ext.bpf.o" > "$R/$req.retained-comparison.txt" < /dev/null
done
printf '0\n' > "$R/candidate.rc"
