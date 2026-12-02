#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfsmall20
V=/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall20/readset
L=/workspaces/.agent-state/kprog-lanes/locks
mkdir -p "$V/verdicts"
touch "$L/generator.want.vfsmall20"
exec 9>"$L/generator"
echo waiting-for-lock > "$V/phase"
flock -x 9
rm "$L/generator.want.vfsmall20"
files=(kprog/x86/micro-prog/x86_abi.py kprog/x86/micro-prog/generate_micro_sim_proofs.py)
git diff --quiet HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py kprog/verify
for p in "${files[@]}"; do cp "$p" "$V/$(basename "$p").before"; done
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  for p in "${files[@]}"; do cp "$V/$(basename "$p").before" "$p"; done
  echo restored > "$V/hunk-state.txt"
 fi
 echo "$rc" > "$V/rc"
 date -u > "$V/ended"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
python3 "$D/make-readset-patch.py" < /dev/null
cp "$D/readset.patch" "$V/applied.patch"
python3 "$D/receipt.py" baseline < /dev/null
git rev-parse HEAD > "$V/source.txt"
git log -1 --format=%H -- kprog/verify > "$V/verification-tool.txt"
sha256sum runner/build-llvmbpf/native_loader/packet-bounds >> "$V/source.txt"
patch --batch -p1 < "$V/applied.patch"
changed=1
git diff --check -- "${files[@]}"
export GEN_LOCK_HELD=1 GEN_SOURCE_PATCH="$V/applied.patch"
loadstage() {
 local stage=$1
 python3 - "$V/$stage.tsv" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);rows=p.read_text().splitlines(True)
for i in range(2):p.with_name(p.stem+'-'+str(i)+'.tsv').write_text(''.join(rows[i::2]))
PY
 local jobs=()
 for i in 0 1; do
  REQ="$V/$stage-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=16-19 VCPUS=2 MEM=3G bash kprog/verify/run_guest.sh 2 "$V/gen" "$V/verdicts" > "$V/$stage-guest-$i.log" 2>&1 < /dev/null &
  jobs+=("$!")
 done
 for job in "${jobs[@]}"; do wait "$job"; done
}
for stage in affected application; do
 echo "$stage-generation" > "$V/phase"
 taskset -c 8-15 python3 /workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/generate.py "$V/$stage.tsv" "$V/gen" /var/tmp/kprog-tmp/vfsmall20-readset 8 < /dev/null
 echo "$stage-load" > "$V/phase"
 loadstage "$stage"
 python3 "$D/receipt.py" "$stage" < /dev/null
done
python3 - <<'PY'
from pathlib import Path
import subprocess,json
v=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall20/readset');out=[]
for line in (v/'affected.tsv').read_text().splitlines():
 r=line.split('\t');obj=v/'gen'/(r[0]+'-'+r[2])/'trusted_x86.bpf.o'
 if obj.exists():
  frame=json.loads(subprocess.check_output(['python3','/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall9/frame.py',str(obj)],text=True));frame.update(app=r[1],entry=r[3]);out.append(frame)
(v/'frames.json').write_text(json.dumps(out,indent=2)+'\n')
PY
python3 "$D/receipt.py" package < /dev/null
printf '%s\n' 'Retain auxiliary stack cells at possible native read offsets' '' 'Design: kprog/docs/design.md specifies specialization of a faithful ISA interpreter to P for the stock verifier.' 'Read offsets include native loads, pops and return PCs. Unknown read addresses retain the complete set of cells. Tracee programs use newly generated B.' > "$V/message.txt"
git status --short --branch -uno -- "${files[@]}" "$D"
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D")
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfsmall20 "$V/message.txt" "${files[@]}" "${receipts[@]}"
changed=0
echo committed > "$V/hunk-state.txt"
git rev-parse HEAD > "$V/production-commit.txt"
unset GEN_LOCK_HELD
flock -u 9
exec 9>&-
echo remaining-generation > "$V/phase"
taskset -c 8-15 python3 /workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/generate.py "$V/remaining.tsv" "$V/gen" /var/tmp/kprog-tmp/vfsmall20-readset 4 < /dev/null
echo remaining-load > "$V/phase"
loadstage remaining
python3 "$D/receipt.py" remaining < /dev/null || check_rc=$?
python3 "$D/receipt.py" package < /dev/null
printf 'Record all-program verification of auxiliary stack read sets\n' > "$V/message-results.txt"
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D")
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfsmall20 "$V/message-results.txt" "${receipts[@]}"
echo complete > "$V/phase"
exit "${check_rc:-0}"
