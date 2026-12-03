#!/bin/bash
set -euo pipefail
cd /workspaces/repository
R=${TRIAL_ROOT:-/workspaces/kprog-raw/verify-fix-scalar13-lifetimes-20261202}
D=kprog/results/verify-fix-20261202/vfscalar13
touch /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar13
exec 9>/workspaces/.agent-state/kprog-lanes/locks/generator
flock -x 9
rm /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar13
export GEN_LOCK_HELD=1
paths=(kprog/x86/x86_sim_local_bpf.h kprog/x86/micro-prog/x86_abi.py)
git diff --exit-code HEAD -- "${paths[@]}"
git rev-parse HEAD > "$R/source-commit.txt"
# Build the one compiler product before generating B.
taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/build.log" 2>&1
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-sha256.txt"
changed=1
cleanup() {
  rc=$?
  if [ "$changed" = 1 ]; then
    git diff -- "${paths[@]}" > "$R/candidate.patch"
    for p in "${paths[@]}"; do git show HEAD:"$p" > "$p"; done
    echo removed > "$R/hunk-state.txt"
  fi
  echo "$rc" > "$R/exit-code.txt"
  exit "$rc"
}
trap cleanup EXIT
python3 "$D/${EDIT_SCRIPT:-edit-lifetimes.py}"
git diff --check -- "${paths[@]}"
git diff -- "${paths[@]}" > "$R/candidate.patch"
printf '%s\n' affected-generation > "$R/phase"
taskset -c 8-15 python3 kprog/verify/gen.py "$R/affected.tsv" "$R/gen" "${SCRATCH_ROOT:-/var/tmp/kprog-tmp/vfscalar13-lifetimes}" 2 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
mkdir -p "$R/verdicts"
REQ="$R/affected.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/guest.log" 2>&1 < /dev/null
TRIAL_ROOT="$R" python3 "$D/check.py" affected
printf '%s\n' application-generation > "$R/phase"
taskset -c 8-15 python3 kprog/verify/gen.py "$R/application.tsv" "$R/gen" "${SCRATCH_ROOT:-/var/tmp/kprog-tmp/vfscalar13-lifetimes}" 4 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
REQ="$R/application.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 4 "$R/gen" "$R/verdicts" > "$R/application-guest.log" 2>&1 < /dev/null
TRIAL_ROOT="$R" python3 "$D/check.py" application
printf '%s\n' corpus-generation > "$R/phase"
taskset -c 8-15 python3 kprog/verify/gen.py "$R/requests.tsv" "$R/gen" "${SCRATCH_ROOT:-/var/tmp/kprog-tmp/vfscalar13-lifetimes}" 4 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
REQ="$R/requests.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 4 "$R/gen" "$R/verdicts" > "$R/corpus-guest.log" 2>&1 < /dev/null
TRIAL_ROOT="$R" python3 "$D/check.py" requests
python3 kprog/verify/groups.py "$R" "$R/verdicts" "$D" "$R/gen"
cp "$R/candidate.patch" "$D/candidate.patch"
cp "$R/compiler-sha256.txt" "$R/source-commit.txt" "$D/"
TRIAL_ROOT="$R" python3 "$D/check.py" counts
cat > "$R/production-message.txt" <<'MSG'
x86 B: preserve pushed pointer cells with compiler-managed lifetimes

Design: a faithful ISA interpreter specialized to P produces B for the stock verifier (kprog/docs/design.md).
PUSH and POP retain the existing pointer representative alongside the unchanged native bytes. Pointer cells use ordinary local storage so the compiler can manage their lifetimes.
MSG
mapfile -d "" receipt_paths < <(git ls-files -z --cached --others --exclude-standard -- "$D")
/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh vfscalar13 "$R/production-message.txt" "${paths[@]}" "${receipt_paths[@]}"
changed=0
echo committed > "$R/hunk-state.txt"
