#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar24
export CASE=$1
export R=/workspaces/kprog-raw/verify-fix-scalar24-${CASE}-20261202
L=/workspaces/.agent-state/kprog-lanes/locks
mkdir -p "$R/verdicts"
python3 - <<'PY'
from pathlib import Path
import os
r=Path(os.environ['R']);entry='perf_go_labels' if os.environ['CASE']=='helper-length' else 'event_execve';app='otel' if os.environ['CASE']=='helper-length' else 'tetragon'
rows=[x for x in Path('/workspaces/kprog-raw/verify-fix-scalar24-20261202/requests.tsv').read_text().splitlines(True) if x.split('\t')[3]]
(r/'affected.tsv').write_text(''.join(x for x in rows if x.split('\t')[3]==entry))
(r/'application.tsv').write_text(''.join(x for x in rows if x.split('\t')[1]==app and x.split('\t')[3]!=entry))
(r/'remaining.tsv').write_text(''.join(x for x in rows if x.split('\t')[1]!=app))
PY
touch "$L/generator.want.vfscalar24"
echo waiting > "$R/phase"
exec 9>"$L/generator"
flock -x 9
rm "$L/generator.want.vfscalar24"
export GEN_LOCK_HELD=1
file=kprog/x86/packet_bounds_ir.cpp
if [ "$CASE" = event-frame ]; then file=kprog/x86/trusted_specializer.py; fi
git diff --quiet HEAD -- "$file" kprog/verify
git rev-parse HEAD > "$R/source-commit.txt"
git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  git diff -- "$file" > "$R/candidate.patch"
  git show HEAD:"$file" > "$file"
  if [ "$CASE" = helper-length ]; then
   taskset -c 8-19 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/restore-build.log" 2>&1
  fi
  echo removed > "$R/hunk-state.txt"
 fi
 echo "$rc" > "$R/exit-code.txt"
 date -u > "$R/ended.txt"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
changed=1
if [ "$CASE" = helper-length ]; then
 python3 kprog/results/verify-fix-20261202/vfscalar21/helper-length-edit.py < /dev/null
 taskset -c 8-19 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/build.log" 2>&1
else
 python3 - <<'PY'
from pathlib import Path
p=Path('kprog/x86/trusted_specializer.py');s=p.read_text();old="    run([llc, '-O1', '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096',"
assert s.count(old)==1
p.write_text(s.replace(old,"    # Compile representable frame offsets; the stock verifier decides stack acceptance.\n"+old.replace('4096','32768')))
PY
fi
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/candidate-compiler-sha256.txt"
git diff --check -- "$file"
git diff -- "$file" > "$R/candidate.patch"
loadstage() {
 local phase=$1
 git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
 python3 - "$R/$phase.tsv" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);rows=p.read_text().splitlines(True)
for i in range(4):p.with_name(p.stem+'-'+str(i)+'.tsv').write_text(''.join(rows[i::4]))
PY
 local jobs=()
 for i in 0 1 2 3; do
  [ -s "$R/$phase-$i.tsv" ] || continue
  REQ="$R/$phase-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-19 VCPUS=2 MEM=3G bash kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/$phase-guest-$i.log" 2>&1 < /dev/null &
  jobs+=("$!")
 done
 for job in "${jobs[@]}"; do wait "$job"; done
}
echo affected-generation > "$R/phase"
taskset -c 8-19 python3 kprog/results/verify-fix-20261202/vfscalar23/generate.py "$R/affected.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar24-${CASE} 8 < /dev/null
echo affected-load > "$R/phase"
loadstage affected
python3 "$D/check.py" affected < /dev/null
cat > "$R/message.txt" <<'MSG'
Preserve zero-extended probe-read lengths in BPF call operands

Design: kprog/docs/design.md specifies that the faithful ISA interpreter is specialized to P and compiled to B for the stock verifier.
Represent the existing u32 probe-read length in the full BPF argument register.
MSG
if [ "$CASE" = event-frame ]; then
cat > "$R/message.txt" <<'MSG'
Compile verifier inputs through the BPF frame offset range

Design: kprog/docs/design.md specifies that the faithful ISA interpreter is specialized to P and compiled to B for the stock verifier.
Allow signed BPF frame offsets to reach the stock verifier's ordinary stack analysis.
MSG
fi
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/$CASE")
git status --short --branch -uno -- "$file" "$D/$CASE"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar24 "$R/message.txt" "$file" "${receipts[@]}"
changed=0
git rev-parse HEAD > "$R/production-commit.txt"
echo committed > "$R/hunk-state.txt"
unset GEN_LOCK_HELD
flock -u 9
exec 9>&-
for phase in application remaining; do
 echo "$phase-generation" > "$R/phase"
 taskset -c 8-19 python3 kprog/results/verify-fix-20261202/vfscalar23/generate.py "$R/$phase.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar24-${CASE} 4 < /dev/null
 echo "$phase-load" > "$R/phase"
 loadstage "$phase"
 python3 "$D/check.py" "$phase" < /dev/null || check_rc=$?
done
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D/$CASE")
printf 'Record per-program verification after %s compilation\n' "$CASE" > "$R/message-results.txt"
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar24 "$R/message-results.txt" "${receipts[@]}"
echo complete > "$R/phase"
exit "${check_rc:-0}"
