#!/bin/bash
set -e
cd /workspaces/repository/kprog/formal
cc -Wall -Wextra -O2 -mno-red-zone -fsanitize=undefined -fno-sanitize-recover=all -I. -I../x86 -I../../vendor/libbpf/src oracles/test_x86_rep_memory_frame_host.c -o build/test_x86_rep_memory_frame_host
exec ./build/test_x86_rep_memory_frame_host
