#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar24
R=/workspaces/kprog-raw/verify-fix-scalar24-20261202
trap 'echo $? > "$R/exit-code.txt"; date -u > "$R/ended.txt"' EXIT
git rev-parse HEAD > "$R/start-commit.txt"
echo generation > "$R/phase"
taskset -c 8-19 python3 kprog/results/verify-fix-20261202/vfscalar23/generate.py "$R/requests.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar24 4 < /dev/null > "$R/generation.log" 2>&1
python3 - "$R" <<'PY'
from pathlib import Path
import sys
r=Path(sys.argv[1]);rows=[x for x in (r/'requests.tsv').read_text().splitlines(True) if x.split('\t')[3]]
for i in range(4):(r/f'load-{i}.tsv').write_text(''.join(rows[i::4]))
PY
echo load > "$R/phase"
git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
jobs=()
for i in 0 1 2 3; do
 REQ="$R/load-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-19 VCPUS=2 MEM=3G bash kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/guest-$i.log" 2>&1 < /dev/null &
 jobs+=("$!")
done
for job in "${jobs[@]}"; do wait "$job"; done
echo complete > "$R/phase"
