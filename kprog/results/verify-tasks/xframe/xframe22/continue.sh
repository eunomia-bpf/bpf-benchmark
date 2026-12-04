#!/bin/bash
set -e
R=/workspaces/kprog-raw/xframe21
while [ ! -f "$R/generate.exit" ] || [ ! -f "$R/load.exit" ]; do sleep 2; done
python3 "$R/prepare-lifetimes.py" < /dev/null
cd /var/tmp/kprog-worktrees/kprog-xframe
git diff --check
git diff > "$R/lifetimes/candidate.patch"
git status --short --branch > "$R/lifetimes/worktree-status.txt"
mkdir -p /var/tmp/kprog-tmp/xframe21/lifetimes/tests
for name in test_x86_stack_cell_tags_host test_invocation_stack_host; do
 cc -O1 -w -fsanitize=undefined -fno-sanitize-recover=undefined -Ivendor/libbpf/include/uapi -Ivendor/libbpf/src -I. "kprog/formal/oracles/$name.c" -o "/var/tmp/kprog-tmp/xframe21/lifetimes/tests/$name"
 "/var/tmp/kprog-tmp/xframe21/lifetimes/tests/$name"
done
setsid nohup bash "$R/lifetimes/generate.sh" > "$R/lifetimes/generate.log" 2>&1 < /dev/null & echo $! > "$R/lifetimes/generate.pid"
setsid nohup taskset -c 8-19 python3 "$R/lifetimes/load-pilots.py" > "$R/lifetimes/load.log" 2>&1 < /dev/null & echo $! > "$R/lifetimes/load.pid"
setsid nohup taskset -c 8-19 python3 "$R/lifetimes/frame-watch.py" > "$R/lifetimes/frames.log" 2>&1 < /dev/null & echo $! > "$R/lifetimes/frame-watch.pid"
echo 0 > "$R/continue.exit"
