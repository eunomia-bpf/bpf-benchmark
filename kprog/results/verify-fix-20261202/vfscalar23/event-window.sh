#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar23
R=/workspaces/kprog-raw/verify-fix-scalar23-event-20261202
L=/workspaces/.agent-state/kprog-lanes/locks
mkdir -p "$R/verdicts"
python3 "$D/event-receipt.py" prepare < /dev/null
touch "$L/generator.want.vfscalar23"
echo waiting > "$R/phase"
exec 9>"$L/generator"
flock -x 9
rm "$L/generator.want.vfscalar23"
export GEN_LOCK_HELD=1
file=kprog/x86/trusted_specializer.py
git diff --quiet HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py kprog/verify
git rev-parse HEAD > "$R/source-commit.txt"
git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  git diff -- "$file" > "$R/candidate.patch"
  git show HEAD:"$file" > "$file"
  echo removed > "$R/hunk-state.txt"
 fi
 echo "$rc" > "$R/exit-code.txt"
 date -u > "$R/ended.txt"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
changed=1
python3 - <<'PY'
from pathlib import Path
p=Path('kprog/x86/trusted_specializer.py');s=p.read_text()
old="    run([llc, '-O1', '-march=bpf', '-mcpu=v4', '-bpf-stack-size=4096',"
new=chr(10).join([
 "    # Emit frames representable by signed BPF offsets and let the stock",
 "    # verifier decide whether the resulting frame meets its stack policy.",
 old.replace('4096','32768')])
assert s.count(old)==1
s=s.replace(old,new)
p.write_text(s)
PY
changed=1
git diff --check -- "$file"
git diff -- "$file" > "$R/candidate.patch"
commit_paths() {
 local rc=0
 /workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar23 "$@" || rc=$?
 if [ "$rc" = 3 ]; then git push -q origin master; else return "$rc"; fi
}
loadstage() {
 local phase=$1
 git log -1 --format=%H -- kprog/verify > "$R/$phase-verify-commit.txt"
 python3 - "$R/$phase.tsv" <<'PY'
from pathlib import Path
import sys
p=Path(sys.argv[1]);rows=p.read_text().splitlines(True)
for i in range(4):p.with_name(p.stem+'-'+str(i)+'.tsv').write_text(''.join(rows[i::4]))
PY
 local jobs=()
 for i in 0 1 2 3; do
  REQ="$R/$phase-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-19 VCPUS=2 MEM=3G bash kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/$phase-guest-$i.log" 2>&1 < /dev/null &
  jobs+=("$!")
 done
 for job in "${jobs[@]}"; do wait "$job"; done
}
echo application-generation > "$R/phase"
taskset -c 8-15 python3 "$D/generate.py" "$R/application.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar23-event 8 < /dev/null
echo application-load > "$R/phase"
loadstage application
python3 "$D/event-receipt.py" application < /dev/null
python3 "$D/event-receipt.py" package < /dev/null
cat > "$R/message-production.txt" <<'MSG'
Compile verifier inputs through the BPF frame offset range

Design: kprog/docs/design.md specifies that the faithful ISA interpreter is specialized to P and compiled to B for the stock verifier.
Allow the compiler backend to emit frames representable by signed BPF offsets. The stock verifier still decides each generated program's stack acceptance. event_execve and every Tetragon program use newly generated B before this commit.
MSG
git status --short --branch -uno -- "$file" "$D"
mapfile -d '' files < <(git ls-files -z --cached --others --exclude-standard -- "$D")
commit_paths "$R/message-production.txt" "$file" "${files[@]}"
changed=0
echo committed > "$R/hunk-state.txt"
git log -1 --format=%H -- "$file" > "$R/production-commit.txt"
unset GEN_LOCK_HELD
flock -u 9
exec 9>&-
echo remaining-generation > "$R/phase"
taskset -c 8-15 python3 "$D/generate.py" "$R/remaining.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar23-event 4 < /dev/null
echo remaining-load > "$R/phase"
loadstage remaining
python3 "$D/event-receipt.py" remaining < /dev/null || check_rc=$?
python3 "$D/event-receipt.py" package < /dev/null
printf 'Record all-program stock verification of large-frame compilation\n' > "$R/message-results.txt"
mapfile -d '' files < <(git ls-files -z --cached --others --exclude-standard -- "$D/event")
commit_paths "$R/message-results.txt" "${files[@]}"
echo complete > "$R/phase"
exit "${check_rc:-0}"
