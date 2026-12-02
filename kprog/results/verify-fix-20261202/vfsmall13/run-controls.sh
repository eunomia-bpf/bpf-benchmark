#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall13
B=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8
trap 'echo $? > "$D/control-rc"; date -u > "$D/control-ended"' EXIT
git rev-parse HEAD > "$D/control-source.txt"
sha256sum kprog/verify/verify_guest.py /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b > "$D/control-binaries.txt"
run() {
 REQ="$1" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=14,15 VCPUS=2 MEM=4G bash kprog/verify/run_guest.sh 2 "$2" "$3" > "$4" 2>&1 < /dev/null
}
echo bcc-control > "$D/control-phase"
mkdir -p "$D/control-verdicts" "$D/current-verdicts"
run "$D/bcc.tsv" "$D/control-gen" "$D/control-verdicts" "$D/control-bcc.log"
echo full-control > "$D/control-phase"
run "$D/all.tsv" "$D/control-gen" "$D/control-verdicts" "$D/control-all.log"
echo bcc-current > "$D/control-phase"
run "$D/bcc.tsv" "$B/gen" "$D/current-verdicts" "$D/current-bcc.log"
echo full-current > "$D/control-phase"
run "$D/all.tsv" "$B/gen" "$D/current-verdicts" "$D/current-all.log"
echo complete > "$D/control-phase"
