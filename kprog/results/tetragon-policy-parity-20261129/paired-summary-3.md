The unchanged-image paired capture finds unequal measured policy work.
Both application phases report `ok`; the native phase installs288 programs
with zero logged native-load failures. This is a diagnostic counterexample
to equal policy coverage in the short check, not a parity success.

Warmup is excluded. Only captures with workers present before/after each
read inside the corresponding shim measurement-command interval enter the
table. Map IDs remain distinct; each delta uses its own actual sample times.
The sampled intervals differ in length, so the counts are not compared as
equal event totals or performance ratios.

| Pinned policy | Baseline observed POST growth | Native observed POST growth |
|---|---:|---:|
| accept | not observed | 408060 |
| bpf | 0 | 0 |
| connect | not observed | 1168519 |
| datagram | 0 | 411898 |
| datagram-518 | 0 | 1831211 |
| fd-install | 0 | 0 |
| file-monitoring | 0 | 44 |
| follow-symlink | not observed | 16467 |
| monitor-kernel-modules | 0 | 0 |
| process-exec-elf-begin | one sample | 12 |
| raw-syscalls | not observed | 13215750 |
| rawtp | not observed | 12 |
| security-socket-connect | not observed | 0 |
| syscalls | not observed | 0 |
| tty | not observed | 0 |

Baseline shim measurement commands are91.672805–101.801608 guest seconds;
its worker duration is10.124889702s and original BPF loads continue through
112.077174s. Native commands span155.731259–325.245196s, while its actual
worker duration is10.087502590s; native loads continue through311.440622s.
Worker-bearing native snapshots begin315.351s. Early native worker
snapshots145–155s are warmup, not the measured interval.

Source explains the asymmetry: frozen Tetragon readiness returns at100
tracked programs with no stability wait (`tetragon.py:31`); the frozen runner
then warms up and asks the shim to measure (`rejit.py:459`). The shim tracks
load quiet and holds the snapshot lock only for enabled native loading
(`libbpfrejit_shim.c:479`, `shim_measure.h:50`). Original baseline loads
therefore continue during its measurement, whereas native measurement
waits for loading. Commit `fd7b7d5d7` introduced that native-only wait.
The baseline snapshot contains182 programs (20 active), versus287 native
programs (32 active). Pinned policy identities and config-map hook links
make the missing measured policy coverage explicit.

Both phases also record EAGAIN output failures. Between their worker-bearing
samples, generic-kprobe EAGAIN grows1748058 in baseline and2437673 in
native; native generic-tracepoint EAGAIN grows7138630. These are global
operation/error counters, not per-policy errors. `POLICY_POST` increments
after successful event output, so zero POST growth is not proof of zero
program calls. Source/layout and all CPU matrices are retained.

Observed policy mode bytes are retained in `paired-diagnosis-3.json`,
including startup transitions0→2. Repeated shared policy configurations
are mode2 in both measured phases; this does not show a native-only mode
configuration change. No image, benchmark, workload, timeout or framework
was changed to enforce a result. The existing rotate is left running and
its data remains recorded; these short-check observations are a caveat,
not a newly invented admission rule. The common synchronization difference
is identified for follow-up; no production repair is deployed here.

`paired-review-3.json` holds all counter vectors, source-map hook associations
and explicit warmup/measurement classification. `paired-capture-3-raw.tar.gz`
retains the complete case and20 observer snapshots, every member compared
directly to its original. Item b now has a concrete source-backed parity
failure; equal-work success remains unachieved. Next ordered investigation
is item c, ARM Cilium loading phases, while the image remains frozen.

The closed original files were retired only after published archives and
every member were compared directly to the originals. Complete raw data
remain in the two capture archives; `closed-capture-retirement.json` maps
every retired path to its archive member. Live controller paths are now
archived; the review and diagnosis JSON files remain current.
