# Production scalar component measurement

Candidate f7c2ad722a5eb0f252cab3ddd5f2ce4307bb10e0: restored numeric spill proof propagation from 0ea82ca30a after interrupted generation.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused (named cohort; application totals belong to census).
Outcome: same B; retained refusal; zero loads.
Frames: {"object": "/workspaces/kprog-raw/xlsframe81/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o", "frames": {".text": {"bytes": 9, "rounded": 32}, "kprobe/trusted": {"bytes": 528, "rounded": 544}}, "rounded_chain": 576}. Processed count of the inherited B3 refusal: 4 (same B, zero loads).
Inherited production layout measurement at 0ea82ca30a: 131 components moved from baseline array storage into full-width frame snapshots; evidence /workspaces/kprog-raw/xlsframe79/measured-components.json. This measurement is not a new frame measurement.
Inherited refusal: B3; processed 4; generated entry-frame initialization at offset -528 before P begins; no individual P instruction. This inherited evidence applies to the new B only when bsame reports same.
Production landed: False. Raw evidence: /workspaces/kprog-raw/xlsframe81.
Exact next step: Read measured-components.json and components-*.json. Use the listed production discriminator components, rather than the older post-layout MIR, to select a semantics-preserving frame allocation change. Restore candidate f7c2ad722a5eb0f252cab3ddd5f2ce4307bb10e0 in a new task worktree, keep the rounded chain at most 512 B, generate through gen.py, compare, and load only a changed unindexed B once.
Blocker: no landed acceptance gain; production component measurements are retained.
No background generation or load remains in this pipeline.
