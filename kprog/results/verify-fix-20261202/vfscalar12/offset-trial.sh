#!/bin/bash
set -euo pipefail
cd /workspaces/repository
R=/workspaces/kprog-raw/verify-fix-scalar12-20261202
D=kprog/results/verify-fix-20261202/vfscalar12
# The preceding trial ends its own writer window before this task begins.
while kill -0 141397 2>/dev/null; do sleep 30; done
printf '%s\n' predecessor-ended > "$R/phase"
cp /workspaces/kprog-raw/verify-fix-scalar11-20261202/hunk-state.txt "$R/predecessor-hunk-state.txt" 2>/dev/null || true
tail -40 /workspaces/kprog-raw/verify-fix-scalar11-20261202/job.log > "$R/predecessor-log-tail.txt"
touch /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar12
exec 9>/workspaces/.agent-state/kprog-lanes/locks/generator
flock -x 9
rm /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar12
export GEN_LOCK_HELD=1
paths=(kprog/x86/x86_sim_local_bpf.h kprog/x86/micro-prog/x86_abi.py)
git diff --exit-code HEAD -- "${paths[@]}"
git rev-parse HEAD > "$R/source-commit.txt"
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-sha256.txt"
changed=1
rollback() {
  rc=$?
  if [ "$changed" = 1 ]; then
    git diff -- "${paths[@]}" > "$R/candidate.patch"
    for p in "${paths[@]}"; do git show HEAD:"$p" > "$p"; done
    echo removed > "$R/hunk-state.txt"
  fi
  echo "$rc" > "$R/exit-code.txt"
  exit "$rc"
}
trap rollback EXIT
python3 "$D/offset-edit.py"
git diff --check -- "${paths[@]}"
git diff -- "${paths[@]}" > "$R/candidate.patch"
cp kprog/results/verify-fix-20261202/vfsleep/requests-sleep-probe.tsv "$R/affected.tsv"
printf '%s\n' affected-generation > "$R/phase"
taskset -c 8-15 python3 kprog/verify/gen.py "$R/affected.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar12 1 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
mkdir -p "$R/verdicts"
printf '%s\n' affected-load > "$R/phase"
REQ="$R/affected.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/affected-guest.log" 2>&1 < /dev/null
python3 - <<'CHECK'
import json
from pathlib import Path
r=Path('/workspaces/kprog-raw/verify-fix-scalar12-20261202')
vs=[json.loads(p.read_text()) for p in (r/'verdicts').glob('*.json')]
(r/'affected-verdicts.json').write_text(json.dumps(vs,indent=2)+'\n')
for v in vs:print(v['key'],v['status'],flush=True)
CHECK
printf '%s\n' affected-complete > "$R/phase"
