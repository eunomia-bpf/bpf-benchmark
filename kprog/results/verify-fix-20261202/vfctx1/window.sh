#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfctx1
V=/workspaces/kprog-raw/verify-fix-ctx1-20261202
L=/workspaces/.agent-state/kprog-lanes/locks
mkdir -p "$V/verdicts"
touch "$L/generator.want.vfctx1"
echo waiting-for-lock > "$V/phase"
exec 9>"$L/generator"
flock -x 9
rm "$L/generator.want.vfctx1"
p=kprog/x86/packet_bounds_ir.cpp
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  cp "$V/packet_bounds_ir.cpp.before" "$p"
  taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$V/restore-build.log" 2>&1
  echo removed > "$V/hunk-state.txt"
 fi
 rm -f "$L/generator.want.vfctx1"
 echo "$rc" > "$V/rc"
 date -u > "$V/ended"
}
trap cleanup EXIT
trap 'exit 130' INT TERM
git diff --quiet HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py kprog/verify
cp "$p" "$V/packet_bounds_ir.cpp.before"
git rev-parse HEAD > "$V/source.txt"
git log -1 --format=%H -- kprog/verify > "$V/verification-tool.txt"
python3 "$D/receipt.py" baseline < /dev/null
changed=1
python3 "$D/edit.py" < /dev/null
git diff --check -- "$p"
git diff -- "$p" > "$V/applied.patch"
echo build > "$V/phase"
taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j4 > "$V/build.log" 2>&1
mkdir -p /var/tmp/kprog-tmp/vfctx1
runner/build-llvmbpf/native_loader/packet-bounds kprog/results/verify-fix-20261202/vfsmall8/projection.ll -o /var/tmp/kprog-tmp/vfctx1/projection.bc > "$V/projection-check.log" 2>&1
llvm-dis-18 /var/tmp/kprog-tmp/vfctx1/projection.bc -o /var/tmp/kprog-tmp/vfctx1/projection.ll
python3 - <<'PY' >> "$V/projection-check.log"
from pathlib import Path
s=Path('/var/tmp/kprog-tmp/vfctx1/projection.ll').read_text()
a=s.split('define i32 @constant_ctx(',1)[1].split('\n}',1)[0]
b=s.split('define i32 @variable_ctx(',1)[1].split('\n}',1)[0]
assert '*(u16 *)($1 + 30)' in a
assert 'load volatile i16' in b and 'ctx_load' not in b
print('constant displacement retained; variable displacement unchanged')
PY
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
  REQ="$V/$stage-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=16-19 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$V/gen" "$V/verdicts" > "$V/$stage-guest-$i.log" 2>&1 < /dev/null &
  jobs+=("$!")
 done
 for job in "${jobs[@]}"; do wait "$job"; done
}
for stage in affected application; do
 echo "$stage-generation" > "$V/phase"
 taskset -c 8-15 python3 "$D/generate.py" "$V/$stage.tsv" "$V/gen" /var/tmp/kprog-tmp/vfctx1 8 < /dev/null
 echo "$stage-load" > "$V/phase"
 loadstage "$stage"
 python3 "$D/receipt.py" "$stage" < /dev/null
done
python3 "$D/receipt.py" package < /dev/null
printf '%s\n' 'Preserve exact constant tracing-context displacements in B' '' 'Design: kprog/docs/design.md requires a faithful ISA interpreter specialized to P for the stock verifier.' 'Represent the same 64-bit context address as a load from the entry context plus its proven constant displacement. Variable offsets retain their original representation. Newly generated inet_sock_set_state reaches its native raw read; the 25-program BCC application check retains every prior acceptance.' > "$V/message.txt"
git status --short --branch -uno -- "$p" "$D"
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D")
set +e
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfctx1 "$V/message.txt" "$p" "${receipts[@]}" > "$V/commit.log" 2>&1
commit_rc=$?
set -e
if [ "$commit_rc" != 0 ] && [ "$commit_rc" != 3 ]; then cat "$V/commit.log";exit "$commit_rc";fi
changed=0
echo committed > "$V/hunk-state.txt"
git log -1 --format=%H -- "$p" > "$V/production-commit.txt"
unset GEN_LOCK_HELD GEN_SOURCE_PATCH
flock -u 9
exec 9>&-
if [ "$commit_rc" = 3 ]; then git push -q origin master > "$V/push-retry.log" 2>&1;fi
echo remaining-generation > "$V/phase"
taskset -c 8-15 python3 "$D/generate.py" "$V/remaining.tsv" "$V/gen" /var/tmp/kprog-tmp/vfctx1 4 < /dev/null
echo remaining-load > "$V/phase"
loadstage remaining
python3 "$D/receipt.py" remaining < /dev/null
python3 "$D/receipt.py" package < /dev/null
printf 'Record per-program verification of tracing-context displacement lowering\n' > "$V/message-results.txt"
mapfile -d '' receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D")
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfctx1 "$V/message-results.txt" "${receipts[@]}" > "$V/receipt-commit.log" 2>&1
echo complete > "$V/phase"
