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

`code-review.json` compares all four pairs of retained kprobe entry blobs. Each1373B body differs at exactly five bytes, all within recorded `this_cpu_off`/`current_task` address operands; rebinding those two symbols makes the bytes equal. Both sides resolve the seven call relocations to the same names: kprog_htab_elem_k4, bpf_get_current_cgroup_id, kprog_htab_elem_k8, kprog_htab_elem_k8, kprog_htab_elem_k8, kprog_htab_elem_k4, kprog_htab_elem_k8. There is no generic lookup dispatch in these retained entries. This does not establish equal callees or map state, and does not substitute functional captures for the timed-run bindings.

All matched original-tag groups have equal installed length sets. One old-only filter group has seven zero-count rows; it remains in the comparison. The current startup capture contains25plans and lacks the hot tracepoint. `capture_d295.py` therefore runs the frozen functional check on the Tetragon subset with CPU16–19/imageSH and captures all installed native programs, canonical proof objects, plans, patches, relocations, symbols and map values after the first tracepoint installation. It keeps the current d295 image and uses check's own1x10s/stats-on defaults. The diagnostic is separate from an image refresh and from official rotate timing.

Analysis provenance correction: while publication62b2b6c75 was queued, the explicit symbol reader was added and its AST check caught one excess closing parenthesis. The private index had already staged that version when the parenthesis was corrected. A subsequent shell command reported that the working source differed from HEAD, but its following independent command still executed the corrected analysis. That execution returned0 and generated `code-review.json`; the exact executed source is retained in the next forward commit, with its hash in `code-review-execution.json`. No production code or benchmark execution was involved. The passed analysis is not replayed to disguise this sequence.
