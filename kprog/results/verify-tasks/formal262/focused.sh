#!/bin/bash
set -eu
cd /var/tmp/kprog-worktrees/kprog-formal262
cc -Wall -Wextra -O2 -mno-red-zone -fsanitize=undefined -fno-sanitize-recover=all -Ikprog/formal -Ikprog/x86 -Ivendor/libbpf/src kprog/formal/oracles/test_x86_rep_memory_frame_host.c -o /var/tmp/kprog-tmp/formal262/test_rep
taskset -c 16-19 /var/tmp/kprog-tmp/formal262/test_rep
cc -Wall -Wextra -O2 -Ikprog/formal kprog/formal/oracles/test_x86_rep_movs_host.c -o /var/tmp/kprog-tmp/formal262/test_contract
taskset -c 16-19 /var/tmp/kprog-tmp/formal262/test_contract
cc -Wall -Wextra -O2 -Ikprog/formal -Ikprog/x86 -Ikprog -Ivendor/libbpf/src kprog/formal/oracles/test_x86_specialization_host.c -o /var/tmp/kprog-tmp/formal262/test_specialization
taskset -c 16-19 /var/tmp/kprog-tmp/formal262/test_specialization
printf 'passed\n' > /workspaces/kprog-raw/formal262/focused.status
