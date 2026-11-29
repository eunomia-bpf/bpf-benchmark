# x86 Tetragon d295 regression

Coordinator2026-11-29T15:21Z makes this the first item under todo section0's2026-11-28T15:52Z block. Compare the exact stats-on runs031935_123087 (4ac11a36f634) and142751_966728 (d29537538491), keeping every program/counter/installation receipt and zero-count group. The initial comparison reuses the retained x86 case reader and ARM pair logic. Source attribution and captured native-link regression follow the actual moved programs and binding/code evidence; no cause is assumed from aggregate timing.

Images stay unchanged until the coordinator's explicit rotate-end line. The validated bounds/branch batch is retained, not replayed. All analysis lives outside the frozen benchmark; raw measurements, workload/settings, kernel and compiler flags stay unchanged.

The exact-run comparison completed15:37:06Z, rc0/0.210s, reproducing eBPF794.769→736.658 and native640.995→997.845ns. Every raw row, original-tag group, zero and installation is in `comparison.json`. Both runs have288 installations, zero captured load errors and zero unmatched native rows.

| Original tag/group | Native ns/call before→after | Calls before→after | Native installed bytes | Baseline shape control ns/call |
|---|---:|---:|---:|---:|
| tracepoint d9601a7cf35a5c65 |778.079→1429.574|1451511857→1119543030|13643→13643|871.482→771.158|
| kprobe93c5f592a9cdde6a |712.261→875.184|1298278924→1002689316|1419→1419|976.639→941.372|
| retkprobe f5ade143c1fe9ba0 |48.156→49.251|491705051→379874166|19253→19253|49.790→51.647|

The first two groups contribute291.232 and65.446ns to the overall increase; retkprobe contributes0.173ns. Group contribution includes invocation mix. Individual instance rows are retained because tags/names can combine bindings and attachments. The per-group baseline controls fall, so the major native increases are not closed as a shared host shift. Equal lengths are not equal call targets or equal work.

Image controller provenance identifies4ac source989b76dd6 and d295 source28feb1363. f4c989f4c is already an ancestor of989b76dd6; by itself it is not newly introduced between these images. The x86 native-link source diff between these image revisions adds efda1c107's full-descriptor precedence and its test. Loader metadata and native-phase startup changes also require attribution; no cause or production fix is claimed yet. `bindings.py` inventories retained same-image functional caches with explicit provenance, separately from the timed-run bindings.
