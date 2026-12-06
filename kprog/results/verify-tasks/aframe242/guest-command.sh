
set -e
trap 's=$?; echo DIAGNOSTIC_STATUS:$s; echo 1 > /proc/sys/kernel/sysrq; echo o > /proc/sysrq-trigger' EXIT
mount -t proc proc /proc
mount -t sysfs sysfs /sys
mount -t tmpfs tmpfs /run
mount -t tmpfs tmpfs /tmp
mount -t tmpfs tmpfs /var/tmp
mount -t 9p -o trans=virtio,version=9p2000.L,access=any ws /workspaces
mkdir /tmp/diag
mount -t 9p -o trans=virtio,version=9p2000.L,access=any diag /tmp/diag
if test ! -f /sys/kernel/tracing/kprobe_events; then mount -t tracefs tracefs /sys/kernel/tracing; fi
printf 'p:kprobes/aframe242_insn do_check+0xa4 idx=+0(%%x28):u32 n=+25756(%%x28):u32\n' > /sys/kernel/tracing/kprobe_events
cat /sys/kernel/tracing/events/kprobes/aframe242_insn/format > /tmp/diag/event-format.txt
echo 262144 > /sys/kernel/tracing/buffer_size_kb
echo 1 > /sys/kernel/tracing/tracing_on
/tmp/diag/count-trace /sys/kernel/tracing/trace_pipe /tmp/diag/counters.json > /tmp/diag/counter.log 2>&1 &
reader=$!
ulimit -l unlimited
insmod /artifacts/kinsn/bpf_arm64_native_lab.ko
export HOME=/root PYTHONDONTWRITEBYTECODE=1 ARCH=arm64 VERIFY_B=/workspaces/kprog-raw/verify-arm64-20261202/bin/verify-b LD_PRELOAD=/tmp/diag/count-load.so
python3 -I /workspaces/repository/kprog/verify/verify_guest.py /tmp/diag/one.tsv /workspaces/kprog-raw/aframe235/gen /tmp/diag/diagnostic 1 /workspaces/kprog-raw/verify-arm64-20261202/inner
unset LD_PRELOAD
kill -TERM "$reader"
wait "$reader"
cat /sys/kernel/tracing/per_cpu/cpu*/stats > /tmp/diag/trace-stats.txt
echo 0 > /sys/kernel/tracing/tracing_on
printf '%s\n' '-:kprobes/aframe242_insn' > /sys/kernel/tracing/kprobe_events
echo DIAGNOSTIC_STATUS:0
echo 1 > /proc/sys/kernel/sysrq
echo o > /proc/sysrq-trigger
