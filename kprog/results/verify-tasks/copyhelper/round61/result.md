# Preserved selector reconstruction and frame allocation

Base 6b72c48f19. Restored private scalar lifetime candidate 60fdd1f0b3 (from 97479ebf4b); new lowering candidate 7243d53b40. Neither candidate landed. Saved work: /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper61-20261205T142742Z.

The lowering now recognizes the unsigned selector structure without request IDs or stack-slot IDs, proves its tag cell, rejects alternate region entries, checks preserved direct spill cells and snapshot dominance, and reconstructs its two restores with zero-valued scratch registers restored. It is integrated after packing in automatic(). Its physical-register pattern remains deliberately narrow. Code growth: 238 Python lines and one freeze row; the restored prerequisite adds 94 insertions and four deletions.

Both named Tetragon allocation diagnostics matched selector B21457, removed slot341, and passed LLVM machine checks at main frame 520 B. Their retained frame is 528 B. The unsigned comparison, tag-kind, in-corridor base-write, and scratch-entry mutation checks all leave input unchanged. These are compiler diagnostics; no executable B was emitted, no bsame comparison or claim occurred, and no checker load occurred.

Slot360 has several lifetimes. Its first value at B21525 has eight restores (B21698/B21841/B47943/B48086/B48254/B48397/B48568/B48711). r5 before B21519 is raw slot325: the tag-domain expression selects the raw source for tags 1..4 and 6, while its alternate adjusted source adds the base only for tag4. The two cases therefore select the raw source for all 256 tags. B21519 adds the zero-extended 14-bit value produced at B21501. The first lifetime can therefore store a narrow offset and reconstruct raw slot325 plus that offset. Slot325 has zero intervening writes in the measured restore corridor. This is a diagnostic algebra candidate; production preconditions for that transformation remain to be implemented.

The first narrow-offset trial used a separate 4-byte cell and kept the other slot360 lifetimes. All eight restores found register0 free as scratch. LLVM machine checks passed, but the frame grew from 520 B to 528 B. The trial is kept as evidence, outside production lowering. Automatic repacking passes machine checks at 520 B: it recovers the eight-byte increase but gives zero further reduction over selector reconstruction. The offset trial is not integrated into production.

Remaining frame evidence:
- x86 Tracee post-3EJcuD retains 520 B, one function. Slot617 has 736 accesses/640 stores; slot616 has 460/211. First sampled slot617 definition: B25867 index37, STD r3; slot616: B0 index6, STD r0.
- x86 Tetragon post-fg2gAp and post-vGBOlO retain 528 B; selector candidate allocation is 520 B. Another eight bytes are required for a single frame at 512 B; the rounded frame at 520 B is 544 B.
- arm64 Tracee post-rLjXt6 retains main/helper 536/40 B (rounded chain 608 B). Slots345/343/342/341 have 26/155/91/126 accesses. Sample first definitions: B1047 index7 STW32 w1, B790 index7 STW32 w8, B770 index9 STD r7, B834 index3 STD r3. These Tracee diagnostics were inherited and inspected, with zero generation or reload this session.

Counts before -> after: copy/fill 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. No new census and no production landing.

Exact next step: read the repacked offset result, then restore both saved patches in a new task worktree. Start from verifier_shaping.py reconstruct_scalar_selection(), round61/offset_probe.py and repack.py, and raw slot360-base-preservation.json. If repacking reduces the frame, generalize the first slot360 lifetime offset split with CFG, width, base-preservation and scratch preconditions, retaining all other lifetimes. Keep only frame reductions. Otherwise inspect a different live peak cell; do not keep the 528 B offset layout. Then address the two Tracee frames from round59/slot-trace.json.gz and round58/frame-evidence.json.gz. Once a chain fits, generate from that source worktree, compare with retained B using bsame, claim and load each changed B once, and land gains. The four requested verdicts remain unfinished.

Raw prefix: /workspaces/kprog-raw/copyhelper61/. Rebuildable MIR prefix: /var/tmp/kprog-tmp/copyhelper61/. No timing or performance run was started.

Repacking finished: {"exit_status": 0, "frames": [520], "passes": [["document", "split_scalar_widths"], ["before_packing_reuse", "document"]]}. No pending job remains.
