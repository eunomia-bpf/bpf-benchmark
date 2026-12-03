#!/bin/bash
set -euo pipefail
cd /workspaces/repository
R=/workspaces/kprog-raw/verify-fix-scalar5-20261202
LOCK=/workspaces/.agent-state/kprog-lanes/locks/generator
case "$1" in
build|build-unlocked)
  if [ "$1" = build ]; then exec 9>"$LOCK"; flock -x 9; fi
  git diff --exit-code HEAD -- kprog/x86/packet_bounds_ir.cpp
  git rev-parse HEAD > "$R/build-commit.txt"
  taskset -c 8-15 make -C runner/build-llvmbpf -f native_loader/CMakeFiles/native_loader_packet_bounds.dir/build.make native_loader/packet-bounds -j2
  sha256sum runner/build-llvmbpf/native_loader/packet-bounds > "$R/compiler-sha256.txt"
  ;;
generate)
  exec 9>"$LOCK"; flock -s 9
  git diff --exit-code HEAD -- kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py
  git rev-parse HEAD > "$R/generation-commit.txt"
  git ls-files kprog/x86 kprog/stock-path kprog/trusted_service.py kprog/trusted_generation.py | xargs sha256sum > "$R/source-sha256.txt"
  taskset -c 8-15 python3 kprog/results/verify-fix-20261202/vfscalar5/requests.py prepare
  taskset -c 8-15 python3 kprog/verify/gen.py "$R/unique.tsv" "$R/gen" /var/tmp/kprog-tmp/vfscalar5 2 < /dev/null || { rc=$?; echo "generation exit $rc; loading completed requests" >&2; [ "$rc" -eq 1 ] || exit "$rc"; }
  python3 kprog/results/verify-fix-20261202/vfscalar5/requests.py expand
  ;;
verify)
  mkdir -p "$R/v0" "$R/v1" "$R/verdicts"
  REQ="$R/part0.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=8-11 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 3 "$R/gen" "$R/v0" > "$R/v0.log" 2>&1 < /dev/null &
  p0=$!
  REQ="$R/part1.tsv" INNER=/workspaces/kprog-raw/verify-baseline-20261202/inner CPUS=12-15 VCPUS=2 MEM=3G sh kprog/verify/run_guest.sh 3 "$R/gen" "$R/v1" > "$R/v1.log" 2>&1 < /dev/null &
  p1=$!
  rc=0; wait "$p0" || rc=$?; wait "$p1" || rc=$?
  for v in "$R/v0" "$R/v1"; do cp -al "$v/"*.json "$v/"*.log.gz "$R/verdicts/"; done
  python3 kprog/verify/groups.py "$R" "$R/verdicts" "$R/summary" "$R/gen"
  echo "$rc" > "$R/verify.rc"; exit "$rc"
  ;;
all)
  bash "$0" build
  bash "$0" generate
  bash "$0" verify
  ;;
esac
