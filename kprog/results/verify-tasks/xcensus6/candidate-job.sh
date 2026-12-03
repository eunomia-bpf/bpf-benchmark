#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-xcensus6
R=/workspaces/kprog-raw/xcensus6/candidate-offset
taskset -c 8-9 g++ -isystem /usr/lib/llvm-18/include -O3 -DNDEBUG -std=gnu++20 kprog/x86/packet_bounds_ir.cpp -o runner/build-llvmbpf/native_loader/packet-bounds /usr/lib/llvm-18/lib/libLLVM-18.so
sha256sum runner/build-llvmbpf/native_loader/packet-bounds kprog/x86/native_lab/native_link/target/release/native-link > "$R/tool-sha256.txt"
taskset -c 8-9 python3 kprog/verify/gen.py /workspaces/kprog-raw/xcensus6/requests.tsv "$R/gen" /var/tmp/kprog-tmp/xcensus6/candidate-offset 2 < /dev/null
mkdir -p "$R/verdicts"
REQ=/workspaces/kprog-raw/xcensus6/requests.tsv MEM=3G CPUS=8-9 VCPUS=2 bash kprog/verify/run_guest.sh 1 "$R/gen" "$R/verdicts" < /dev/null
python3 /workspaces/.agent-state/kprog-lanes/coordinator/tools/vlog.py "$R"/verdicts/*.log.gz > "$R/vlog-summary.tsv"
cat "$R/vlog-summary.tsv"
echo completed > "$R/completed"
