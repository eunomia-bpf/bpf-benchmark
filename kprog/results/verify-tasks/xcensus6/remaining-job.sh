#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-xcensus6
R=/workspaces/kprog-raw/xcensus6/bcc-remaining
taskset -c 8-9 python3 kprog/verify/gen.py /workspaces/kprog-raw/xcensus6/bcc-remaining.tsv "$R/gen" /var/tmp/kprog-tmp/xcensus6/bcc-remaining 2 < /dev/null
mkdir -p "$R/verdicts"
REQ=/workspaces/kprog-raw/xcensus6/bcc-remaining.tsv MEM=3G CPUS=8-9 VCPUS=2 bash kprog/verify/run_guest.sh 1 "$R/gen" "$R/verdicts" < /dev/null
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py "$R"/verdicts/*.log.gz > "$R/vlog-summary.tsv"
cat "$R/vlog-summary.tsv"
echo completed > "$R/completed"
