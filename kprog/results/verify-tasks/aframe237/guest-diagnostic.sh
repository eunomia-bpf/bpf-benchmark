#!/bin/sh
set -eu
T=/sys/kernel/tracing
[ -e "$T/kprobe_events" ] || mount -t tracefs tracefs "$T"
mkdir -p /tmp/diag/counters
# Level 1 omits backtracking's duplicate "%d: " messages.
# The three formats cover dispatch and both forms of pruned instruction visits.
cat /proc/kallsyms | grep -E ' [tT] (verbose|bpf_verifier_vlog)(\.|$)' > /tmp/diag/counters/symbols.txt
SYM=$(awk '$3 == "verbose" && $2 == "t" {print "0x" $1; exit}' /proc/kallsyms)
[ -n "$SYM" ]
printf '%s\n' "$SYM" > /tmp/diag/counters/probe-address.txt
if ! printf 'p:aframe237/dispatch %s fmt=+0(%%x1):string idx=%%x2:u64\n' "$SYM" >> "$T/kprobe_events"; then
 cat "$T/error_log" > /tmp/diag/counters/probe-error.txt 2>&1 || true
 dmesg | tail -12 > /tmp/diag/counters/dmesg.txt
 exit 1
fi
printf 'p:aframe237/pruned %s fmt=+0(%%x1):string idx=%%x2:u64\n' "$SYM" >> "$T/kprobe_events"
printf 'p:aframe237/branch_pruned %s fmt=+0(%%x1):string idx=%%x3:u64\n' "$SYM" >> "$T/kprobe_events"
printf 'fmt == "%%d: "\n' > "$T/events/aframe237/dispatch/filter"
printf 'fmt ~ "%%d: safe*"\n' > "$T/events/aframe237/pruned/filter"
printf 'fmt ~ "*from %%d to %%d%%s: safe*"\n' > "$T/events/aframe237/branch_pruned/filter"
for event in dispatch pruned branch_pruned; do
 printf 'hist:keys=idx:size=131072:sort=hitcount\n' > "$T/events/aframe237/$event/trigger"
 cat "$T/events/aframe237/$event/format" > "/tmp/diag/counters/$event-format.txt"
 cat "$T/events/aframe237/$event/filter" > "/tmp/diag/counters/$event-filter.txt"
done
cat /proc/kallsyms | grep -E ' [tT] verbose(\.|$)' > /tmp/diag/counters/symbols.txt
printf '1\n' > "$T/events/aframe237/enable"
export LD_PRELOAD=/tmp/diag/state_log.so STATE_LOG_FILE=/tmp/diag/full-state.log
python3 -I /workspaces/repository/kprog/verify/verify_guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/aframe235/gen /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner
unset LD_PRELOAD
printf '0\n' > "$T/events/aframe237/enable"
for event in dispatch pruned branch_pruned; do
 cat "$T/events/aframe237/$event/hist" > "/tmp/diag/counters/$event-hist.txt"
done
cat "$T/kprobe_profile" > /tmp/diag/counters/kprobe-profile.txt
printf 'full-run counters collected\n' > /tmp/diag/counters/done
