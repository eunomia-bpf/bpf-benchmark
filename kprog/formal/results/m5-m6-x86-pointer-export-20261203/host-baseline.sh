#!/bin/bash
cd /var/tmp/kprog-worktrees/kprog-formal72/kprog/formal || exit 2
ulimit -v 6291456
sed 's@"../../x86/x86_sim_inline.h"@"/workspaces/repository/kprog/x86/x86_sim_inline.h"@' oracles/test_x86_inline_binding_host.c > build/baseline-inline-host.c
gcc -D__COMPCERT__ -include oracles/compcert_memory_host.h -Wall -Wextra -O2 -fsanitize=undefined -fno-sanitize-recover=undefined -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src build/baseline-inline-host.c -o build/baseline-inline-host && ./build/baseline-inline-host
rc=$?; echo $rc > /workspaces/kprog-raw/formal72/host-baseline.exit
