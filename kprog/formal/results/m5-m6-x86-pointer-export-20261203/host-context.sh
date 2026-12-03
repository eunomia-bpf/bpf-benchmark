#!/bin/bash
set -e
cd /var/tmp/kprog-worktrees/kprog-formal72/kprog/formal
ulimit -v 6291456
for adapter in 0 1; do
 flags=; if test "$adapter" = 1; then flags=-D__COMPCERT__; fi
 gcc -std=c11 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined -DKPROG_X86_PROGRAM_EXPORT=1 -D__bpf_fastcall= $flags -include oracles/compcert_memory_host.h -include oracles/x86_program_environment_host.h -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src -c build/x86_context_skb.bpf.c -o build/x86_context_program_host.o
 gcc -std=c11 -Wall -Wextra -O1 -fsanitize=undefined -fno-sanitize-recover=undefined -DSKB=1 -DADAPTER=$adapter oracles/test_x86_context_program_host.c build/x86_context_program_host.o -o build/test_x86_context_program_host
 ./build/test_x86_context_program_host
done
