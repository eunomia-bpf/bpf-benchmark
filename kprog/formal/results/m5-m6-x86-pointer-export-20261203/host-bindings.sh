#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-formal72/kprog/formal
ulimit -v 6291456
for program in 0 1; do
 flags=; if test "$program" = 1; then flags=-DKPROG_X86_PROGRAM_EXPORT=1; fi
 gcc -D__COMPCERT__ $flags -include oracles/compcert_memory_host.h -Wall -Wextra -O2 -fsanitize=undefined -fno-sanitize-recover=undefined -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src oracles/test_x86_inline_binding_host.c -o build/test_x86_inline_binding_host
 ./build/test_x86_inline_binding_host
done
