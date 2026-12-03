#!/bin/bash
set -euo pipefail
cd /workspaces/repository
D=kprog/results/verify-fix-20261202/vfscalar14
R=${R:-/workspaces/kprog-raw/verify-fix-scalar14-offset-20261202}
mkdir -p "$R"
touch /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar14
exec 9>/workspaces/.agent-state/kprog-lanes/locks/generator
flock -x 9
rm /workspaces/.agent-state/kprog-lanes/locks/generator.want.vfscalar14
export GEN_LOCK_HELD=1
paths=(kprog/x86/x86_sim_local_bpf.h kprog/x86/micro-prog/x86_abi.py)
if [ "${CONTEXT:-0}" = 1 ]; then paths+=(kprog/x86/packet_bounds_ir.cpp); fi
git diff --exit-code HEAD -- "${paths[@]}"
git rev-parse HEAD > "$R/source-commit.txt"
git log -1 --format=%H -- kprog/verify > "$R/verify-commit.txt"
taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/build.log" 2>&1
sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-sha256.txt"
cleanup() {
 rc=$?
 git diff -- "${paths[@]}" > "$R/candidate.patch"
 for p in "${paths[@]}"; do git show HEAD:"$p" > "$p"; done
 if [ "${CONTEXT:-0}" = 1 ]; then taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/restore-build.log" 2>&1; fi
 echo removed > "$R/hunk-state.txt"
 echo "$rc" > "$R/exit-code.txt"
 exit "$rc"
}
trap cleanup EXIT
python3 "${EDIT:-$D/offset-edit.py}" < /dev/null
git diff --check -- "${paths[@]}"
if [ "${CONTEXT:-0}" = 1 ]; then taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2 > "$R/candidate-build.log" 2>&1; sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/candidate-compiler-sha256.txt"; fi
cp "${REQUESTS:-kprog/results/verify-fix-20261202/vfsleep/requests-sleep-probe.tsv}" "$R/affected.tsv"
echo affected-generation > "$R/phase"
taskset -c 8-15 python3 kprog/verify/gen.py "$R/affected.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar14 1 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
mkdir -p "$R/verdicts"
echo affected-load > "$R/phase"
REQ="$R/affected.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 2 "$R/gen" "$R/verdicts" > "$R/guest.log" 2>&1 < /dev/null
echo affected-complete > "$R/phase"
