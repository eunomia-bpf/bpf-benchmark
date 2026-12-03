#!/bin/bash
cd /workspaces/repository/kprog/formal || exit 2
for adapter in 0 1; do
 flags=; if test "$adapter" = 1; then flags=-D__COMPCERT__; fi
 for source in x86_pointer:X86Pointer x86_helpers:X86Helpers; do
   src=c/${source#*:}.c
   if test "${source#*:}" = X86Helpers; then src=/workspaces/kprog-raw/formal73/X86Helpers-before.c; fi
   cc -std=c11 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined $flags \
     -include oracles/compcert_memory_host.h -Ic -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src \
     -c "$src" -o build/${source%:*}_baseline73.o || exit $?
 done
 cc -std=c11 -O1 -fsanitize=undefined -fno-sanitize-recover=undefined \
   -I../../vendor/libbpf/include/uapi -I../../vendor/libbpf/src oracles/test_x86_helpers_binding_host.c \
   build/x86_helpers_baseline73.o build/x86_pointer_baseline73.o -o build/test_x86_helpers_baseline73 || exit $?
 echo "baseline adapter=$adapter"
 ./build/test_x86_helpers_baseline73
 echo "baseline adapter=$adapter exit=$?"
done
