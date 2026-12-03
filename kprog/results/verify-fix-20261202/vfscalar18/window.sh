#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar18
export R=/workspaces/kprog-raw/verify-fix-scalar18-20261202
mkdir -p "$R"
L=/workspaces/.agent-state/kprog-lanes/locks
touch "$L/generator.want.vfscalar18"
echo waiting > "$R/phase"
exec 9>"$L/generator"
flock -x 9
rm "$L/generator.want.vfscalar18"
export GEN_LOCK_HELD=1
paths=(kprog/x86/micro-prog/x86_abi.py kprog/x86/micro-prog/generate_micro_sim_proofs.py kprog/x86/x86_sim_local_bpf.h kprog/x86/x86_sim_inline.h kprog/x86/packet_bounds_ir.cpp)
git diff --quiet HEAD -- "${paths[@]}"
git rev-parse HEAD > "$R/source-commit.txt"
git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
changed=0
cleanup() {
 rc=$?
 if [ "$changed" = 1 ]; then
  git diff -- "${paths[@]}" > "$R/candidate.patch"
  for p in "${paths[@]}"; do git show HEAD:"$p" > "$p"; done
  taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/restore-build.log" 2>&1
  echo removed > "$R/hunk-state.txt"
 fi
 echo "$rc" > "$R/exit-code.txt"
 date -u > "$R/ended.txt"
 exit "$rc"
}
trap cleanup EXIT
changed=1
python3 "$D/edit.py" < /dev/null
taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/build.log" 2>&1
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-sha256.txt"
git diff --check -- "${paths[@]}"
git diff -- "${paths[@]}" > "$R/candidate.patch"
cp /workspaces/kprog-raw/verify-separate-20261201/requests.tsv "$R/requests.tsv"
cp kprog/results/verify-fix-20261202/vfscalar13/tag-storage/affected.tsv "$R/affected.tsv"
python3 -c 'from pathlib import Path;import os;r=Path(os.environ["R"]);rows=(r/"requests.tsv").read_text().splitlines(True);aff=set((r/"affected.tsv").read_text().splitlines(True));(r/"application.tsv").write_text("".join(x for x in rows if x.split("\t")[1]=="tetragon" and x not in aff));(r/"remaining.tsv").write_text("".join(x for x in rows if x.split("\t")[1]!="tetragon"))' < /dev/null
mkdir -p "$R/verdicts"
loadstage() {
 local phase=$1
 python3 -c 'import sys;from pathlib import Path;p=Path(sys.argv[1]);rows=p.read_text().splitlines(True)
for i in range(2):p.with_name(p.stem+"-"+str(i)+".tsv").write_text("".join(rows[i::2]))' "$R/$phase.tsv" < /dev/null
 local jobs=()
 for i in 0 1; do
  REQ="$R/$phase-$i.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/$phase-guest-$i.log" 2>&1 < /dev/null &
  jobs+=("$!")
 done
 for job in "${jobs[@]}"; do wait "$job"; done
}
for phase in affected application remaining; do
 echo "$phase-generation" > "$R/phase"
 taskset -c 8-15 python3 kprog/verify/gen.py "$R/$phase.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar18 2 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
 echo "$phase-load" > "$R/phase"
 loadstage "$phase"
 python3 kprog/results/verify-fix-20261202/vfscalar16/check.py "$phase" < /dev/null
done
cp "$R/counts.tsv" "$R/candidate.patch" "$R/source-commit.txt" "$R/verify-commit.txt" "$R/compiler-sha256.txt" "$D/"
cp "$R/all-verdicts.json" "$D/"
cat > "$R/message-production.txt" <<'MSG'
Preserve pushed pointer cells with scalar-cell storage lifetimes

Design: a faithful ISA interpreter specialized to P produces B for the stock verifier (kprog/docs/design.md).
PUSH and POP retain full-width pointer representatives. Scalar-only cells
remain ordinary values, while pointer cells preserve types through spills.
Auxiliary cells end their storage lifetime after the last observable read.
MSG
git status --short --branch -uno -- "${paths[@]}" "$D"
mapfile -d "" receipts < <(git ls-files -z --cached --others --exclude-standard -- "$D")
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar18 "$R/message-production.txt" "${paths[@]}" "${receipts[@]}"
changed=0
echo committed > "$R/hunk-state.txt"
echo complete > "$R/phase"
