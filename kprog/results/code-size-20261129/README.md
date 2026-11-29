Kernel-reported code size from the completed frozen checks on x86 image
`4ac11a36f634` and ARM image `43f4b317480f`. The table sums every completed
original/native replacement pair in each application startup. Each pair
uses the original eBPF JIT compiled in that same native startup, paired
by process/thread and descriptors. No activity or program-name filter is
applied. Repeated program instances count separately.

| Architecture | App | Paired loads | JIT bytes | Native bytes | Native / JIT |
|---|---|---:|---:|---:|---:|
| x86_64 | otelcol-ebpf-profiler/profiling | 14 | 167,706 | 138,472 | 82.57% |
| x86_64 | bcc/set | 25 | 7,965 | 5,968 | 74.93% |
| x86_64 | cilium/agent | 99 | 424,727 | 341,052 | 80.30% |
| x86_64 | tetragon/observer | 288 | 2,472,912 | 2,099,675 | 84.91% |
| x86_64 | tracee/monitor | 169 | 2,068,918 | 1,746,584 | 84.42% |
| x86_64 | katran | 1 | 13,641 | 10,117 | 74.17% |
| aarch64 | otelcol-ebpf-profiler/profiling | 13 | 142,808 | 103,384 | 72.39% |
| aarch64 | bcc/set | 23 | 8,920 | 9,016 | 101.08% |
| aarch64 | cilium/agent | 33 | 151,504 | 108,032 | 71.31% |
| aarch64 | tetragon/observer | 91 | 803,680 | 661,584 | 82.32% |
| aarch64 | tracee/monitor | 34 | 396,792 | 391,840 | 98.75% |
| aarch64 | katran | 1 | 14,456 | 9,952 | 68.84% |

The operator's half-code-size reference corresponds to 50% in the last
column. These are measurements, not a new acceptance threshold or tuning
result. ARM Cilium has only its completed startup loads and no native
workload result; ARM Tracee records zero BPF calls in both measurement
windows. Program sets differ between architectures and startup states;
do not infer cross-architecture parity from the totals.

`jited_prog_len` is in-memory executable program length, including JIT
subprograms, not ELF/debug data, maps, compiler binaries or allocation
padding. See `vendor/linux-framework/kernel/bpf/syscall.c:5114` and
`bpfopt/shim/shim_native_loader.h:219`. Full per-load records, line numbers
and source log members are in `sizes.json`; raw logs remain in the
published original archives. `measure.py` reads those archives in place.
None of the twelve observed native/JIT totals reaches 50%. The x86 totals
range from 74.17% to 84.91%; ARM totals range from 68.84% to 101.08%, with
Cilium limited to partial startup. The separate `snapshot-crosscheck.json`
compares all available post-phase program IDs and lengths with these load
records; every matched length agrees. This cross-check uses existing data.
