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
if ! printf 'p:aframe240/dispatch %s fmt=+0(%%x1):string idx=%%x2:u64\n' "$SYM" >> "$T/kprobe_events"; then
 cat "$T/error_log" > /tmp/diag/counters/probe-error.txt 2>&1 || true
 dmesg | tail -12 > /tmp/diag/counters/dmesg.txt
 exit 1
fi
printf 'p:aframe240/pruned %s fmt=+0(%%x1):string idx=%%x2:u64\n' "$SYM" >> "$T/kprobe_events"
printf 'p:aframe240/branch_pruned %s fmt=+0(%%x1):string idx=%%x3:u64\n' "$SYM" >> "$T/kprobe_events"
printf 'fmt == "%%d: "\n' > "$T/events/aframe240/dispatch/filter"
printf 'fmt ~ "%%d: safe*"\n' > "$T/events/aframe240/pruned/filter"
printf 'fmt ~ "*from %%d to %%d%%s: safe*"\n' > "$T/events/aframe240/branch_pruned/filter"
for event in dispatch pruned branch_pruned; do
 cat "$T/events/aframe240/$event/trigger" > "/tmp/diag/counters/$event-trigger-available.txt"
 cat "$T/events/aframe240/$event/format" > "/tmp/diag/counters/$event-format.txt"
 cat "$T/events/aframe240/$event/filter" > "/tmp/diag/counters/$event-filter.txt"
done
uname -a > /tmp/diag/counters/uname.txt
if [ -f /proc/config.gz ]; then zcat /proc/config.gz | grep -E 'HIST_TRIGGERS|TRACING|FTRACE|KPROBE' > /tmp/diag/counters/config.txt; fi
cat "$T/README" > /tmp/diag/counters/tracing-readme.txt
for spec in 'hist:keys=idx' 'hist:keys=common_pid' 'traceon'; do
 printf '%s\n' "$spec" >> /tmp/diag/counters/minimal-attempts.txt
 if printf '%s\n' "$spec" > "$T/events/aframe240/dispatch/trigger"; then
  printf 'accepted\n' >> /tmp/diag/counters/minimal-attempts.txt
 else
  printf 'rejected\n' >> /tmp/diag/counters/minimal-attempts.txt
 fi
 cat "$T/error_log" >> /tmp/diag/counters/minimal-errors.txt 2>&1 || true
done
cat "$T/events/aframe240/dispatch/trigger" > /tmp/diag/counters/trigger-final.txt
printf 'setup inspection completed; no B load\n' > /tmp/diag/counters/done
