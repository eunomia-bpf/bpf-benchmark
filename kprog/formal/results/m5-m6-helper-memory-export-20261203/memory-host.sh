#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
for adapter in 0 1; do
 flags=; if test "$adapter" = 1; then flags=-D__COMPCERT__; fi
 for source in x86_pointer:X86Pointer x86_memory:X86Memory; do
   cc -std=c11 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined $flags \
     -include oracles/compcert_memory_host.h -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src \
     -c c/${source#*:}.c -o build/${source%:*}_memory73.o || exit $?
 done
 cc -std=c11 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined $flags \
   -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src oracles/test_x86_memory_read_host.c \
   build/x86_memory_memory73.o build/x86_pointer_memory73.o -o build/test_x86_memory73 || exit $?
 echo "memory adapter=$adapter"
 ./build/test_x86_memory73
 echo "memory adapter=$adapter exit=$?"
done
