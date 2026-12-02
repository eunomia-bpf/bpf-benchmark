#!/bin/bash
set -euo pipefail
cd /workspaces/repository
export R=/workspaces/kprog-raw/verify-fix-scalar20-context-20261202
D=kprog/results/verify-fix-20261202/vfscalar21
O=/workspaces/kprog-raw/verify-fix-scalar21-20261202
mkdir -p "$O" "$R/verdicts"
git rev-parse HEAD > "$O/start-commit.txt"
git log -1 --format=%H -- kprog/verify > "$O/verify-commit.txt"
awk -F '\t' '$2!="tetragon" && $4!=""' "$R/requests.tsv" > "$O/remaining.tsv"
python3 - "$O" <<'PY'
from pathlib import Path
import sys
o=Path(sys.argv[1]);rows=(o/'remaining.tsv').read_text().splitlines(True)
for i in range(2):(o/('remaining-'+str(i)+'.tsv')).write_text(''.join(rows[i::2]))
PY
load_remaining() {
 local jobs=()
 for i in 0 1; do
  REQ="$O/remaining-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$O/$1-guest-$i.log" 2>&1 < /dev/null &
  jobs+=("$!")
 done
 for job in "${jobs[@]}"; do wait "$job"; done
}
echo retained-load > "$O/phase"
load_remaining retained
echo missing-generation > "$O/phase"
taskset -c 8-15 python3 "$D/generate.py" "$O/remaining.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar21 2 < /dev/null > "$O/generation.log" 2>&1
echo new-load > "$O/phase"
load_remaining new
echo summarize > "$O/phase"
python3 "$D/summarize.py" < /dev/null > "$O/summary.log" 2>&1
echo complete > "$O/phase"
