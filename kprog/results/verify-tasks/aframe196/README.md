# aframe196: memory-offset capture storage

aframe196: memory-offset capture storage reduced; candidate d6b217dda8 committed, not landed.

Restored candidates on master 5000209cc0:
9ae92ae9ce — Reduce tag-update frontend temporary storage (61d7e25379).
f785dac625 — Avoid temporary storage for constant decoded register reads (8de4c5fcc5).
fccadcf888 — Reduce arm64 entry-input frontend temporary storage (1e89d8530f).
cc5aa56d57 — Reduce constant destination and non-SP write capture storage (9dbf706c48).
ec8c1f8ac7 — Fold constant write captures without duplicating value expansions (fee79ceb0f).
1ac8877fe4 — Reduce decoded constant memory-offset capture storage (first candidate).
d6b217dda8 — Reduce memory-offset capture storage without duplicate modifier expansions (current candidate).

Predecessor measurement completed: fee79ceb0f diagnostic has 445152 allocations and 4243669 entry instructions; promotion exited 134 at 6186296 KiB in PromotePass. Generated locus 117952 is ARM64_SIM_LICENSE(), the final declaration. The memory-offset allocation family appears 6000 times per named slot; the retained top20 histogram includes 60000 memory-offset captures.

The current implementation captures index-presence, immediate and optional modified index in their original order, then computes pre/post-suppressed immediate plus optional index using unsigned 64-bit addition. It removes nested offset captures and the result capture, and has one modifier expansion. This follows design.md, 按程序特化 step 2: “simulator 在编译期针对这份数据做特化。由于从编译器的视角看指令数组是常量”.

Focused current-candidate O0/O2: 13824 cases agree in each build, including dynamic operand side effects; frontend instructions 79801 -> 32077 and allocations 14463 -> 5215. Focused 1927-byte BTF contents agree; optimized dynamic instruction shapes differ. Test helper supplies observable modifier results and records calls and argument evaluation order; the modifier implementation is unchanged.

First candidate 1ac8877fe4: focused O0/O2 cases and BPF instructions/BTF agree. Production post-5VMIVk frontend exited -6 (signal 6) after 70.1 s, peak 5470532 KiB, LLVM out of memory. Preprocessed bytes 387305324. Active generated locus 11592 is a paired-load instruction, through stack writes to ARM64_SIM_L_TAG_SET's __ti capture at verifier_range_shaping.h:182. Its g0 diagnostic was stopped by this task after preprocessing when the compact candidate replaced it; retained logs belong to that candidate.

Counts before -> after (retained census; no refresh): bcc 23/23 -> 23/23; cilium 28/28 -> 28/28; katran 1/1 -> 1/1; otel 6/13 -> 6/13; tetragon 66/115 -> 66/115; tracee 137/169 -> 137/169; total 261/349 -> 261/349.
Named cohort: 20 (Tracee 13, OTel 7). Zero B comparisons, claims, loads, new verdicts or landings.

Current candidate d6b217dda8: production post-5VMIVk frontend exited -6 (signal 6) after 77.6 s, peak 6117760 KiB, LLVM out of memory. Active generated locus 81691 is a 32-bit store at SP + 156 through stack-write tag maintenance to the dynamic tag-word update loop at verifier_range_shaping.h:201. No B.

Background diagnostic PID 208903 writes compact/{measurement.rc,candidate-instructions.json,phases.tsv,promotion.log,promotion.time}. Generation and diagnostic compiler processes use the 6 GiB address-space bound. Expected finish 2026-12-06T12:49:00Z. The diagnostic driver drops the task worktree after its final source use when generation.rc exists; worktree-drop.log records the save/removal. No receipt auto-update runs.

Exact next step: read the compact production and diagnostic outputs once, record allocation counts, frontend/promotion status, peak and last pass. If either frontend or promotion remains above the bound, restore d6b217dda8's seven-commit chain on current master in a fresh task worktree and reduce the largest remaining measured allocation family, using the active stack-tag capture locus as instruction evidence. If both are bounded, implement the bounded production frontend with BTF function/type metadata retained, then generate only the eligible named requests, compare the two prescribed retained refused B through bsame.py, claim each changed B and load each reserved B once outside generation memory limits in the 16 GiB guest; land when named requests gain. Read retained verdicts before generation. The production frontend failure is already recorded; run no repetition of that candidate.
Blocker: production frontend/promotion memory bound; current-candidate production failed; diagnostic is in progress.
