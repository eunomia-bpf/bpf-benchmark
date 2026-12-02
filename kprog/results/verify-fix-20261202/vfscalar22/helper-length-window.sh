#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar22
export R=/workspaces/kprog-raw/verify-fix-scalar22-helper-length-20261202
L=/workspaces/.agent-state/kprog-lanes/locks
mkdir -p "$R/verdicts"
touch "$L/generator.want.vfscalar22"
echo waiting > "$R/phase"
exec 9>"$L/generator"
flock -x 9
rm "$L/generator.want.vfscalar22"
export GEN_LOCK_HELD=1
f=kprog/x86/packet_bounds_ir.cpp
git diff --quiet HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py kprog/verify
git rev-parse HEAD > "$R/source-commit.txt"
git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  git diff -- "$f" > "$R/candidate.patch"
  git show HEAD:"$f" > "$f"
  taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/restore-build.log" 2>&1
  echo removed > "$R/hunk-state.txt"
 fi
 echo "$rc" > "$R/exit-code.txt"
 date -u > "$R/ended.txt"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
changed=1
python3 kprog/results/verify-fix-20261202/vfscalar21/helper-length-edit.py < /dev/null
taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/candidate-build.log" 2>&1
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/candidate-compiler-sha256.txt"
git diff --check -- "$f"
git diff -- "$f" > "$R/candidate.patch"
python3 - <<'PY'
from pathlib import Path
import os
r=Path(os.environ['R']);rows=Path('/workspaces/kprog-raw/verify-separate-20261201/requests.tsv').read_text().splitlines(True)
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
 taskset -c 8-15 python3 kprog/results/verify-fix-20261202/vfscalar20/generate.py "$R/$phase.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar22-helper 4 < /dev/null
 echo "$phase-load" > "$R/phase"
 loadstage "$phase"
 python3 "$D/receipt.py" "$phase" < /dev/null
done
python3 "$D/receipt.py" package < /dev/null
cat > "$R/message-production.txt" <<'MSG'
Preserve zero-extended probe-read lengths in BPF call operands

Design: kprog/docs/design.md specifies that the faithful ISA interpreter is specialized to P and compiled to B for the stock verifier.
Represent the existing u32 probe-read length in the full BPF argument register. The affected OTel program and its application use newly generated B.
MSG
git status --short --branch -uno -- "$f" "$D"
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/helper-length")
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar22 "$R/message-production.txt" "$f" "${receipts[@]}"
changed=0
git rev-parse HEAD > "$R/production-commit.txt"
echo committed > "$R/hunk-state.txt"
unset GEN_LOCK_HELD
flock -u 9
exec 9>&-
echo remaining-generation > "$R/phase"
taskset -c 8-15 python3 kprog/results/verify-fix-20261202/vfscalar20/generate.py "$R/remaining.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar22-helper 2 < /dev/null
echo remaining-load > "$R/phase"
loadstage remaining
python3 "$D/receipt.py" remaining < /dev/null || check_rc=$?
python3 "$D/receipt.py" package-all < /dev/null
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/helper-length")
printf 'Record all-program verification of probe-read argument widening\n' > "$R/message-results.txt"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar22 "$R/message-results.txt" "${receipts[@]}"
echo complete > "$R/phase"
exit "${check_rc:-0}"
