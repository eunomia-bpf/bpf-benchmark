Work evidence for the frozen functional check on image `4ac11a36f634`.
The current terminal ledger is
`usage-completed-work-20261128T2229Z.json` includes all six completed
application files. The original controller remains `functional_pass=false`
because Tracee's shutdown panic interrupted its console result.

| Application | Actual application work |
|---|---|
| OTel | Both measurement windows contain increasing unwind attempts and frames, captured stacks, and the ten profiler program-array targets. Every captured native target matches a native-load ID. Both measured active post-phase program IDs are native. |
| BCC | Both phases run `stress_ng_bcc_hook_hot` with the same configuration and return 0; durations are 11.018922014 and 11.019151391 seconds. All 17 measured active post-phase program IDs are native. |
| Cilium | Both phases run the forward and reverse endpoint packet workers; each returns 0 with recorded transmit errors 0. All three measured active post-phase program IDs are native; 99 native replacements complete with zero native-load failures. |
| Tetragon | Both six-stressor workloads return 0 with identical configurations, including eventfd, mmap, udp, sock, sockfd and sockpair. All 24 measured active post-phase IDs are native; 288 native replacements complete with zero native-load failures. |
| Tracee | Both seven-stressor workloads return 0 with identical configurations; durations are 10.041487955 and 10.035427926 seconds. All 66 measured active post-phase IDs are native; 169 replacements complete with zero native-load failures. |
| Katran | Both phases use the same four packet workers and 65,535-flow settings. Successful packets exactly match XDP entry counts: 22,358,682 for eBPF and 20,617,969 for native. The VIP and backend counters increase inside both workload windows. |

The OTel reader uses the canonical packaged producer's DWARF layout and C
metric keys 5 and 6. The producer matches the accepted inventory. Two snapshots
inside each measurement window give:

| Phase | Snapshot uptime | Unwind-attempt growth | Unwind-frame growth | Maximum captured stack | Maximum tail calls |
|---|---|---:|---:|---:|---:|
| eBPF | 93.47–97.43 | 33,670,466 | 30,913,735 | 36 | 10 |
| Native | 127.00–131.34 | 35,700,535 | 32,685,524 | 34 | 9 |

Exact layouts, records, map IDs, targets and observations are in
`../core-header-route-20261128/usage-unwind-20261128T2156Z.json`.
These observations establish useful unwinding and the recorded native targets
inside the actual workload windows. The sparse captures describe sampled
execution; exhaustive dynamic-event parity and timing remain separate evidence.

Cilium's worker configurations differ only in the endpoint IPs assigned by
each application startup: baseline `10.244.0.146` ↔ `10.244.0.251`, native
`10.244.0.153` ↔ `10.244.0.77`. Both directions retain the same worker settings.
Baseline transmitted counts are 4,694,537 and 4,688,703; entry-program counts
are 4,694,549 and 4,688,715. Native transmitted counts are 4,907,678 and
4,977,289; native entry-program counts are 4,907,690 and 4,977,300. The
observed entry counts exceed transmitted counts by 11–12 calls in both phases.
Exact worker output, configuration and program counters remain in the ledger.

Tetragon's workload durations are 10.096313161 seconds for eBPF and
10.052716035 seconds for native. Its work snapshots capture fourteen stress
processes inside each measurement window: uptime 98.72 in 97.821922–107.922712
for eBPF, and uptime 205.57 in 151.759059–213.963822 for native.
The available native policy-POST observations remain at 1,781 through that
work snapshot. The eBPF total reaches 368,670 in the later snapshot at uptime
108.33, beyond its measurement window. These sparse observations establish
the captured workload processes and policy-counter visibility; exact policy
event parity remains a separate question. Both workload outputs and all
program counters stay in the terminal ledger.

Tracee's application file reports `ok`. Its recorded work ends at guest uptime
298.864933; the kernel's null `netfs` retry callback panics at 338.232455 during
shutdown. The exact stack, disassembly and raw archive are in
`tracee-shutdown/`. This preserves the failed check outcome alongside the
completed application evidence; the unchanged-image retry remains in progress.

Katran's within-window VIP counter growth is 15,292,575 packets and 764,628,750
bytes for eBPF (uptime 96.57–103.37), and 14,452,694 packets and 722,634,700
bytes for native (128.66–135.63). Both phases also show backend counter growth.
The source increments these `lb_stats` fields after selecting a destination and
looking up the VIP and backend statistics maps. These are sparse, non-atomic
observations of useful load-balancer work. All packet workers return 0; their
nonzero transmit errors remain in the ledger and raw output. No exact dynamic
event parity or performance conclusion follows from these functional checks.

The unchanged-image retry has now completed OTel, BCC, Cilium and Tetragon.
OTel's inside-window attempt/frame growth is 37,567,488/34,472,018 for eBPF
and 40,645,529/37,192,215 for native; captured maximum stack lengths are 35/41
and maximum tail-call counts 10/12. Both inside-window native snapshots resolve
all ten program-array targets to recorded native IDs. The packaged layout is
reused on the same runtime image; exact records are in
`retry-unwind-work-20261128T2236Z.json`.

Tetragon's retry completes 288 native replacements with zero load failures;
all 34 programs with measured post-phase activity have native IDs. Both
six-stressor workloads return 0 (10.099179470 and 10.099561858 seconds).
Fourteen stress processes appear inside each workload phase. The captured
policy-POST totals remain at startup values in both phases; these snapshots
do not demonstrate exact event parity. Workload output and program counters
are in `retry-tetragon-work-20261128T2238Z.json`, and the source-defined policy
reader output is `../core-header-route-20261128/retry-policy-work-20261128T2237Z.json`.
Tracee and Katran remain pending in this retry.

Tracee's retry then completed at 22:42:08Z with case exit 0 and application
status `ok`. The same image completes 169 native replacements with zero load
failures; all 66 programs with measured post-phase activity have native IDs.
Both seven-stressor workloads return 0 (10.042834039 and 10.032820361 seconds).
The console records the artifact path and exits without the earlier kernel
panic. `retry-tracee-work-20261128T2242Z.json` preserves the case result, counters
and workload output. The original shutdown failure remains preserved; no
compiler, kernel or image change was needed for this retry. Katran is pending.

The retry closed at 22:44:29Z: all six cases return 0, all six application
files report `ok`, native-load failures are zero, and the controller records
`functional_pass=true` and `image_unchanged=true` on `4ac11a36f634`.
`retry-final-20261128T2245Z.json` preserves all application counters and work
outputs. Native replacements are 14/25/99/288/169/1; all measured active
post-phase IDs are native (2/17/2/34/66/1 for OTel/BCC/Cilium/Tetragon/Tracee/Katran).

Katran's four workers use the same settings and return 0 in both phases.
Successful packets total 20,525,967 for eBPF against 20,525,968 XDP entries,
and 22,587,908 for native against the same number of entries. The one-call
surplus in the eBPF phase and all transmit errors remain recorded. Within-window
VIP packets/bytes increase from 22,103,761/1,105,188,050 to
36,553,200/1,827,660,000 for eBPF, and from 24,812,755/1,240,637,750 to
40,972,049/2,048,602,450 for native. Both backend counters increase too.
These complete the recorded functional work observations. The coordinator's
full x86 rotate remains the timing step; exact dynamic-event parity retains
the limitations already described above.
