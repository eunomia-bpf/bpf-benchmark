#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar22
export CASE=${1:-helper-length}
export R=/workspaces/kprog-raw/verify-fix-scalar22-${CASE}-20261202
L=/workspaces/.agent-state/kprog-lanes/locks
mkdir -p "$R/verdicts"
touch "$L/generator.want.vfscalar22"
echo waiting > "$R/phase"
exec 9>"$L/generator"
flock -x 9
rm "$L/generator.want.vfscalar22"
export GEN_LOCK_HELD=1
paths=(kprog/x86/packet_bounds_ir.cpp)
if [ "$CASE" = frame ]; then paths=(kprog/x86/micro-prog/x86_abi.py kprog/x86/micro-prog/generate_micro_sim_proofs.py); fi
git diff --quiet HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py kprog/verify
git rev-parse HEAD > "$R/source-commit.txt"
git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  git diff -- "${paths[@]}" > "$R/candidate.patch"
  for f in "${paths[@]}"; do git show HEAD:"$f" > "$f"; done
  taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/restore-build.log" 2>&1
  echo removed > "$R/hunk-state.txt"
 fi
 echo "$rc" > "$R/exit-code.txt"
 date -u > "$R/ended.txt"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
changed=1
if [ "$CASE" = frame ]; then
 git apply --check "$D/readset.patch"
 git apply "$D/readset.patch"
else
 python3 kprog/results/verify-fix-20261202/vfscalar21/helper-length-edit.py < /dev/null
fi
taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/candidate-build.log" 2>&1
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/candidate-compiler-sha256.txt"
git diff --check -- "${paths[@]}"
git diff -- "${paths[@]}" > "$R/candidate.patch"
python3 - <<'PY'
from pathlib import Path
import os
r=Path(os.environ['R']);entry='perf_unwind_hotspot' if os.environ['CASE']=='frame' else 'perf_go_labels';rows=Path('/workspaces/kprog-raw/verify-separate-20261201/requests.tsv').read_text().splitlines(True)
(r/'affected.tsv').write_text(''.join(x for x in rows if x.split('\t')[3]=='perf_go_labels'))
(r/'application.tsv').write_text(''.join(x for x in rows if x.split('\t')[1]=='otel' and x.split('\t')[3]!='perf_go_labels'))
(r/'remaining.tsv').write_text(''.join(x for x in rows if x.split('\t')[1]!='otel' and x.split('\t')[3]))
PY
loadstage() {
 local phase=$1
 python3 - "$R/$phase.tsv" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);rows=p.read_text().splitlines(True)
for i in range(2):p.with_name(p.stem+'-'+str(i)+'.tsv').write_text(''.join(rows[i::2]))
PY
 local jobs=()
 for i in 0 1; do
  REQ="$R/$phase-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/$phase-guest-$i.log" 2>&1 < /dev/null &
  jobs+=("$!")
 done
 for job in "${jobs[@]}"; do wait "$job"; done
}
for phase in affected application; do
 echo "$phase-generation" > "$R/phase"
 taskset -c 8-15 python3 kprog/results/verify-fix-20261202/vfscalar20/generate.py "$R/$phase.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar22-${CASE} 4 < /dev/null
 echo "$phase-load" > "$R/phase"
 loadstage "$phase"
 python3 "$D/receipt.py" "$phase" < /dev/null
done
python3 "$D/receipt.py" package < /dev/null
if [ "$CASE" = helper-length ]; then
cat > "$R/message-production.txt" <<'MSG'
Preserve zero-extended probe-read lengths in BPF call operands

Design: kprog/docs/design.md specifies that the faithful ISA interpreter is specialized to P and compiled to B for the stock verifier.
Represent the existing u32 probe-read length in the full BPF argument register. The affected OTel program and its application use newly generated B.
MSG
else
cat > "$R/message-production.txt" <<'MSG'
Retain auxiliary stack values only at possible native read offsets

Design: kprog/docs/design.md specifies specialization of a faithful ISA interpreter to P for the stock verifier.
Retain representatives read by native memory accesses, pops and returns. An unknown read retains the full set. The hotspot regression and the OTel application use newly generated B before this commit.
MSG
fi
git status --short --branch -uno -- "${paths[@]}" "$D"
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/$CASE")
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar22 "$R/message-production.txt" "${paths[@]}" "${receipts[@]}"
changed=0
git rev-parse HEAD > "$R/production-commit.txt"
echo committed > "$R/hunk-state.txt"
unset GEN_LOCK_HELD
flock -u 9
exec 9>&-
echo remaining-generation > "$R/phase"
taskset -c 8-15 python3 kprog/results/verify-fix-20261202/vfscalar20/generate.py "$R/remaining.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar22-${CASE} 2 < /dev/null
echo remaining-load > "$R/phase"
loadstage remaining
python3 "$D/receipt.py" remaining < /dev/null || check_rc=$?
python3 "$D/receipt.py" package-all < /dev/null
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/$CASE")
printf 'Record all-program verification of probe-read argument widening\n' > "$R/message-results.txt"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar22 "$R/message-results.txt" "${receipts[@]}"
echo complete > "$R/phase"
exit "${check_rc:-0}"
