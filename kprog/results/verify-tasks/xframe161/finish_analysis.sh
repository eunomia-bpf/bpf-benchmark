#!/bin/bash
set -eu
R=/workspaces/kprog-raw/xframe161
test -f "$R/diagnostic/finished.utc"
test -s "$R/diagnostic/visits.tsv"
test -s "$R/diagnostic/full-state.log.gz"
taskset -c 16-19 python3 "$R/analyze.py" > "$R/analyzer.log" 2>&1 < /dev/null
taskset -c 16-19 python3 "$R/loops.py" > "$R/loops.log" 2>&1 < /dev/null
taskset -c 16-19 python3 "$R/state_targets.py" > "$R/state-targets.log" 2>&1 < /dev/null
taskset -c 16-19 python3 "$R/incoming_states.py" > "$R/incoming-states.log" 2>&1 < /dev/null
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py "$R/diagnostic/verdicts/x86_kvm_corpus_20261201_164031_677736-post-0s9h2j.log.gz" > "$R/diagnostic/vlog.txt" < /dev/null
date -u +%FT%TZ > "$R/analysis.finished"
