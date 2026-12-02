#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10
V="$D/tagword-trial"
B=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8
cp "$V/requests.tsv" "$V/affected.tsv"
cp "$B/requests.tsv" "$V/requests.tsv"
grep "$(printf '\t')tetragon$(printf '\t')" "$V/requests.tsv" > "$V/tetragon.tsv"
echo tetragon-generation > "$V/phase"
taskset -c 8-15 python3 "$B/generate.py" "$V/tetragon.tsv" "$V/gen" /var/tmp/kprog-tmp/vfsmall10-tagword 4 < /dev/null
REQ="$V/tetragon.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=14,15 VCPUS=2 MEM=4G bash kprog/verify/run_guest.sh 2 "$V/gen" "$V/verdicts" > "$V/tetragon-guest.log" 2>&1 < /dev/null
python3 "$D/check-stack.py" tetragon < /dev/null
echo all-generation > "$V/phase"
taskset -c 8-15 python3 "$B/generate.py" "$B/unique.tsv" "$V/gen" /var/tmp/kprog-tmp/vfsmall10-tagword 4 < /dev/null
python3 "$D/alias-stack.py" < /dev/null
echo all-loads > "$V/phase"
REQ="$B/part0.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-11 VCPUS=2 MEM=3G bash kprog/verify/run_guest.sh 2 "$V/gen" "$V/verdicts" > "$V/v0.log" 2>&1 < /dev/null &
p0=$!
REQ="$B/part1.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=12-15 VCPUS=2 MEM=3G bash kprog/verify/run_guest.sh 2 "$V/gen" "$V/verdicts" > "$V/v1.log" 2>&1 < /dev/null &
p1=$!
rc=0
wait "$p0" || rc=$?
wait "$p1" || rc=$?
[ "$rc" = 0 ]
python3 "$D/check-stack.py" all < /dev/null
python3 kprog/verify/groups.py "$V" "$V/verdicts" "$V/summary" "$V/gen" < /dev/null
python3 "$D/finish-stack.py" < /dev/null
echo complete > "$V/phase"
