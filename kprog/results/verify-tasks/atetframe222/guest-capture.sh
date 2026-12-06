#!/bin/bash
set -eu
out=/workspaces/kprog-raw/atetframe222/diagnostic
mkdir -p "$out"
mount -t tracefs tracefs /sys/kernel/tracing
tr=/sys/kernel/tracing
cat /proc/kallsyms > "$out/kallsyms.txt"
printf '%s\n' 'p:kprog222_visit verbose_linfo insn=$arg2:s32 caller=%x30:x64' > "$tr/kprobe_events"
echo 262144 > "$tr/buffer_size_kb"
echo mono > "$tr/trace_clock"
python3 /workspaces/kprog-raw/atetframe222/count-trace.py > "$out/counter.log" 2>&1 < /dev/null &
counter_pid=$!
for n in $(seq 1 50); do test -f "$out/counter.ready" && break; sleep 0.1; done
test -f "$out/counter.ready"
echo 1 > "$tr/events/kprobes/kprog222_visit/enable"
export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b
export LD_PRELOAD=/workspaces/kprog-raw/atetframe222/state_log.so STATE_LOG_FILE="$out/full-state.log"
set +e
python3 -I /workspaces/repository/kprog/verify/verify_guest.py /workspaces/kprog-raw/atetframe210/atetframe210-001.tsv /workspaces/kprog-raw/atetframe210/gen "$out" 1 /workspaces/kprog-raw/verify-arm64-20261202/inner
rc=$?
set -e
unset LD_PRELOAD
echo 0 > "$tr/events/kprobes/kprog222_visit/enable"
touch "$out/counter.stop"
wait "$counter_pid"
for stat in "$tr"/per_cpu/cpu*/stats; do printf '%s\n' "$stat"; cat "$stat"; done > "$out/trace-buffer-stats.txt"
cat "$tr/kprobe_profile" > "$out/kprobe-profile.txt"
printf '%s\n' "$rc" > "$out/verify_guest.rc"
printf 'ATETFRAME222_CAPTURE_STATUS:%s\n' "$rc"
exit "$rc"
