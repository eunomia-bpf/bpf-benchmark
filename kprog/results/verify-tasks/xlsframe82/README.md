# Discriminator frame allocation

Candidate 4a2155af778b57506ebd8eb739cf8b7ebf79709a: saturation ordering of the unchanged private-frame interference graph, with static-degree fallback when saturation does not reduce total cell bytes. Restores numeric spill candidate f7c2ad722a.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 accepted / 1 refused (named cohort; application totals belong to census).
Outcome: same B; retained refusal; zero loads.
Frames: {"object": "/workspaces/kprog-raw/xlsframe82/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v/trusted_x86.bpf.o", "frames": {".text": {"bytes": 9, "rounded": 32}, "kprobe/trusted": {"bytes": 528, "rounded": 544}}, "rounded_chain": 576}. First refusal B3; processed 4.
Measured cause: B3 is generated entry-frame initialization before P begins; no individual P instruction. The measured rounded call-chain frame exceeds 512 bytes.
Retained-input coloring measurement: {"input": "retained xlsframe79 pre-layout MIR; offline allocation estimate, not new generated B frame size", "source": "4a2155af77", "request": "post-LSEu4v", "layout": [{"document": 1, "components": 482, "scalar_components": 101, "full_scalar_components": 7, "numeric_proof_iterations": 2, "discriminator_components": 104, "accesses": 15425, "scratch": 1290}, {"document": 2, "components": 1, "scalar_components": 1, "full_scalar_components": 0, "numeric_proof_iterations": 1, "discriminator_components": 0, "accesses": 3, "scratch": 3}], "allocation": [{"cells": 399, "edges": 13462, "degree_bytes": 352, "saturation_bytes": 352, "selected_bytes": 352, "degree_colors": 44, "selected_colors": 44, "document": 2, "reused_cells": 0}]}. This estimate is distinct from the newly generated B frame measurement.
Checks: seven numeric proof cases passed; 1312 graph cases (2624 valid colorings), 475 smaller allocations, zero byte increases.
Production landed: False. Raw evidence: /workspaces/kprog-raw/xlsframe82.
Exact next step: Read the indexed retained verdict and map its first instruction to P. Use coloring-measurements.json and frames.log to choose the next semantics-preserving storage change. Restore candidate 4a2155af778b57506ebd8eb739cf8b7ebf79709a in a fresh wt.sh worktree; generate only post-LSEu4v, compare with this retained B, and load only changed unindexed B once.
Blocker: no landed acceptance gain.
No generation or load remains in this pipeline after this receipt is written.
