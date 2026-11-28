Work evidence for the frozen functional check on image `4ac11a36f634`.
The current terminal ledger is
`../core-header-route-20261128/usage-progress-20261128T2158Z.json`.

| Application | Actual application work |
|---|---|
| OTel | Both measurement windows contain increasing unwind attempts and frames, captured stacks, and the ten profiler program-array targets. Every captured native target matches a native-load ID. Both measured active post-phase program IDs are native. |
| BCC | Both phases run `stress_ng_bcc_hook_hot` with the same configuration and return 0; durations are 11.018922014 and 11.019151391 seconds. All 17 measured active post-phase program IDs are native. |
| Cilium | Both phases run the forward and reverse endpoint packet workers; each returns 0 with recorded transmit errors 0. All three measured active post-phase program IDs are native; 99 native replacements complete with zero native-load failures. |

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

Tetragon, Tracee and Katran are still in the current check. Their
application and work evidence will be collected as their cases close.
