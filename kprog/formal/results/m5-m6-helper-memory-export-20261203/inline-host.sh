#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
status=0
for program in 0 1; do
 flags=; if test "$program" = 1; then flags=-DKPROG_X86_PROGRAM_EXPORT=1; fi
 cc -D__COMPCERT__ $flags -include oracles/compcert_memory_host.h -Wall -Wextra -O2 -fsanitize=undefined -fno-sanitize-recover=undefined -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src oracles/test_x86_inline_binding_host.c -o build/test_x86_inline73 || exit $?
 echo "inline program=$program"
 ./build/test_x86_inline73
 rc=$?; echo "inline program=$program exit=$rc"; if [ "$rc" != 0 ]; then status=$rc; fi
done
exit "$status"
