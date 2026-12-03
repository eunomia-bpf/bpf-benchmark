#!/bin/bash
D=/workspaces/kprog-raw/xregress2
cd /var/tmp/kprog-worktrees/kprog-xregress2 || exit 1
sha256sum /workspaces/repository/kprog/verify/{run_guest.sh,verify_guest.py,verify_b.cpp,gen.py} /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b > "$D/verification-before-load.sha256"
git -C /workspaces/repository log -1 --format=%H -- kprog/verify > "$D/verify-commit-before-load.txt"
REQ="$D/requests.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-9 VCPUS=2 MEM=3G bash kprog/verify/run_guest.sh 2 "$D/gen" "$D/verdicts" < /dev/null
rc=$?
printf '%s\n' "$rc" > "$D/loads.exit"
sha256sum /workspaces/repository/kprog/verify/{run_guest.sh,verify_guest.py,verify_b.cpp,gen.py} /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b > "$D/verification-after-load.sha256"
exit "$rc"
