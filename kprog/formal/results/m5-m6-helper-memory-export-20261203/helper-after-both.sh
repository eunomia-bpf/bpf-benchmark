#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
for adapter in 0 1; do
 flags=; if test "$adapter" = 1; then flags=-D__COMPCERT__; fi
 for source in x86_pointer:X86Pointer x86_helpers:X86Helpers; do
   cc -std=c11 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined $flags \
     -include oracles/compcert_memory_host.h -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src \
     -c c/${source#*:}.c -o build/${source%:*}_after73.o || exit $?
 done
 cc -std=c11 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined \
   -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src oracles/test_x86_helpers_binding_host.c \
   build/x86_helpers_after73.o build/x86_pointer_after73.o -o build/test_x86_helpers_after73 || exit $?
 echo "after adapter=$adapter"
 ./build/test_x86_helpers_after73
 echo "after adapter=$adapter exit=$?"
done
