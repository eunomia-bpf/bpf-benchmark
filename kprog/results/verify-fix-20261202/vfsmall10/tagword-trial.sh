#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10
V="$D/pointer-consistent"
B=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8
L=/workspaces/.agent-state/kprog-lanes/locks
mkdir -p "$V"
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  patch -R -p1 < "$V/applied.patch"
  echo restored > "$V/hunk-state.txt"
 fi
 rm -f "$L/generator.want.vfsmall10"
 echo "$rc" > "$V/rc"
 date -u > "$V/ended"
}
trap cleanup EXIT
touch "$L/generator.want.vfsmall10"
exec 9>"$L/generator"
echo waiting > "$V/phase"
flock -x 9
rm -f "$L/generator.want.vfsmall10"
echo acquired > "$V/phase"
export GEN_LOCK_HELD=1
export GEN_SOURCE_PATCH="$V/applied.patch"
git diff --quiet HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py
git rev-parse HEAD > "$V/source.txt"
sha256sum runner/build-llvmbpf/native_loader/packet-bounds /workspaces/kprog-raw/verify-separate-20261201/bin/verify-b /workspaces/.agent-state/kprog-ck/build-x86/arch/x86/boot/bzImage >> "$V/source.txt"
cp "$D/pointer.patch" "$V/applied.patch"
patch -p1 < "$V/applied.patch"
changed=1
echo patched > "$V/hunk-state.txt"
grep 'post-MtIuQx' "$B/requests.tsv" > "$V/requests.tsv"
echo generation > "$V/phase"
taskset -c 8-15 python3 "$B/generate.py" "$V/requests.tsv" "$V/gen" /var/tmp/kprog-tmp/vfsmall10-tagword 4 < /dev/null
mkdir -p "$V/verdicts"
echo check > "$V/phase"
REQ="$V/requests.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=14,15 VCPUS=2 MEM=4G bash kprog/verify/run_guest.sh 1 "$V/gen" "$V/verdicts" > "$V/guest.log" 2>&1 < /dev/null
python3 kprog/verify/groups.py "$V" "$V/verdicts" "$V/summary" "$V/gen" < /dev/null
python3 /workspaces/kprog-raw/verify-fix-small-20261202/vfsmall9/frame.py "$V/gen/x86_kvm_corpus_20261201_143829_608812-post-MtIuQx/trusted_x86.bpf.o" > "$V/frame.json" < /dev/null
if python3 - "$V" <<'PY'
from pathlib import Path
import json,sys
p=Path(sys.argv[1]); rs=[json.loads(f.read_text()) for f in (p/'verdicts').glob('*.json')]
assert len(rs)==1 and rs[0]['status']=='accepted',rs
PY
then
 echo affected-accepted > "$V/phase"
 # Continue in this window only after the affected program is accepted.
 # The next script is prepared before starting this job.
 bash "$D/continue-stack.sh" < /dev/null
 changed=0
 echo committed > "$V/hunk-state.txt"
else
 echo affected-refused > "$V/phase"
fi
