Arm64 manifest reconciliation and native input recovery

Snapshot 2026-12-06T09:47:11.571885+00:00. Generation and verification source 7f1174e557fec634688639460893bd22bb6fc3ac, on master. Production changes: zero. This receipt covers the 24 manifest-only requests from aframe165; it regenerates only post-zI4Shd and post-m1Ugyx.

The completed aframe165 pipeline published one B and recorded one first-load refusal: post-HZ4h1r, instruction B11999, processed 16777217. Its other 21 requests ended with allocation diagnostics at the 6 GiB address-space bound: 17 during C-to-unoptimized-LLVM-IR translation, four during LLVM O2 optimization. The initial three requests post-5VMIVk, post-9J99bs and post-DhFDLr all ended during C-to-unoptimized-LLVM-IR translation. Their command logs contain no resident-memory peak measurement; allocation-errors.tsv records the peak as unrecorded and records the 6291456 KiB address-space bound separately. No repeated generation or load was used to obtain a peak. aframe165 report.py --commit produced receipt a4714cf6f1f89febab1d520f6a0ee0488077045b.

Both native inputs are recovered from same-run retained artifacts. post-zI4Shd is generic_retkprobe_event in bpf_generic_retkprobe_v61.native.o; post-m1Ugyx is tail_handle_snat_fwd_ipv4 in bpf_host.native.o. All source instructions match the retained requests post-fSeJSO and post-L40QZp respectively except map-descriptor immediates in 20 and 143 LD_IMM64 instructions. Register fields, offsets and the second immediate remain equal; descriptor substitutions form a one-to-one mapping. The retained native-link command records the exact symbol, the symbol exists in the native ELF, and the ELF digest matches the frozen application object. recovery.json records paths, digests, differing instruction indices and the final original load line.

Each recovered request uses its own original metadata. post-zI4Shd retains socktrack_map max_entries=1 (the matched request has 32000). post-m1Ugyx retains its original global values, including interface settings. Each generation runs under a 6 GiB bound with resident-memory measurement; Spark KVM loads use a 16 GiB guest outside that bound. bsame.py computes canonical B identity before vindex claim; these request ids have no earlier indexed B. Claim states retained and busy stop before loading. Each reserved changed B is loaded once and added to the index.

The first launch wrapper referenced an unavailable timing utility and started no compiler. Its output is retained under launch-failure/. The corrected launcher uses process resource accounting. Startup worker requests use selector 1; active jobs use selector 168, so only the active worker can load them.

Cohort statuses: {"generation-error": 21, "refused": 3}. Earlier first loads: 1; new first loads: 2; retained index reuse: 0.

Accepted / manifest total, fixed aframe162 snapshot before this cohort versus this cohort after. Concurrent tasks keep their own receipts; this table carries forward every acceptance in that baseline.

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

New load summaries are in vlog.tsv; exact reasons, source identities, canonical comparison and indexed first-load evidence are in instruction-evidence.json. Generation resource records: {"generation-0.resource": {"address_space_limit_kib": 6291456, "maximum_child_resident_kib": 3606020, "returncode": 0, "seconds": 143.16395637200185}, "generation-1.resource": {"address_space_limit_kib": 6291456, "maximum_child_resident_kib": 2548940, "returncode": 0, "seconds": 86.33741061399633}}.

Exact next step: Review post-m1Ugyx at B643 (1478 processed instructions) and post-zI4Shd at B38282 (16777217 processed instructions), using instruction-evidence.json and the retained checker logs. Reduce the measured frontend/O2 allocation cost for the 21 requests recorded in allocation-errors.tsv; the next source change generates only its named still-refused requests. For checker refusals use the first instruction and processed count in vlog.tsv. The unchanged aframe168 task worktree was dropped after generation and packaging.

Blockers: historical generation logs do not record resident-memory peaks. Allocation failures produced no B and have no checker instruction. Refusals retain their measured instruction evidence. No performance or paper work ran.
