# Result and continuation

The frame/value investigation and candidate comparison are complete. The cursor-reuse candidate did not reduce the frame. No production change landed and no new B was loaded. Counts accepted/refused remain Tetragon 0/15 and Tracee 0/6. The other nineteen requests retain their verdicts.

Source commits from the completed task worktree:
- a752791fc9 restores the saved copy lowering.
- 944098e9ef is the first cursor edit on the adjacent pattern.
- 733559f345 restores that adjacent pattern and applies cursor reuse to the measured 64-bit loop at 0xb9c.
The final delta against a752791fc9 is 3 production lines added, 3 removed, and one freeze-open row. Patch copies for all three commits are under /workspaces/kprog-raw/arange49/source-commits/.

Before/after retained frame evidence is complete for both representatives: main 512 -> 616 bytes, helper 40 -> 32 bytes. The arange48 block-1877 lifetime witness maps to the new iterator at source loop 0xb9c. The cursor X11 is already initialized at 0xb94 and incremented at 0xba8; the removed header definition duplicates it with iterator * 8. All 256 possible unsigned eight-bit bounds produce equal original and candidate cursor/compare sequences. Generated C differs only by that assignment removal and the include path. This records the measured frame increase and a specific duplicated value; complete attribution of the other spills remains open.

Both generations completed with exit 0 before 2026-12-05T13:44:11Z. bsame.py reports different executable relocations for both candidates; both have main/helper frames of 616/32 bytes and a rounded 672-byte chain. No candidate was loaded. No generation, diagnostic, or guest-load process remains running.

The new lifetime analysis gives a thirty-nine-cell peak at block 30118, compared with forty at the earlier block-1877 witness. Allocation still needs forty-two colors. Fixed bytes remain 280; the conservative main-frame floor is 592 bytes. The duplicate cursor definition accounts for one live cell but its removal does not change the allocated frame.

The task worktree was dropped after generation and analysis. wt.sh retained its commits and empty uncommitted patch at /workspaces/kprog-raw/worktrees-saved/kprog-arange49-20261205T134640Z/. Source-commits/ also retains the three source patches.

Durable outputs: /workspaces/kprog-raw/arange49/cursor-gen/<request>/gen.json and trusted_arm64.bpf.o, completion marker cursor-exit.txt, log cursor-generate.log. Compiler intermediates: /var/tmp/kprog-tmp/arange49/cursor-gen/. The stopped preliminary generation is retained in diagnostic-gen/ and generate.log and has no verdict.

Exact next step: create the next task worktree with wt.sh and restore the saved lowering as its source context. Start at kprog/verifier_shaping.py:arm64_counted_region_plan and reuse_frame_storage, kprog/arm64/micro-prog/generate_micro_sim_proofs.py:render_program, and the candidate generated/trusted_arm64.bpf.before.mir and ordered.mir under /var/tmp/kprog-tmp/arange49/cursor-gen/<request>/. Use /workspaces/kprog-raw/arange49/lifetimes.json (full graph), the committed lifetimes-summary.json, and arange48/outside-frame-slots.json and spill-definitions.json to trace the remaining mixed-use spills and 32/224-byte aggregates to their existing source cells. Recompute cursor-derived addresses at their reads where equality is established. The main frame still needs 136 bytes removed to fit with the helper; recoloring or removing this one iterator-derived definition is insufficient.

After a new source change, generate only these two still-refused representatives, compare with their latest retained B using bsame.py, and keep same objects' verdicts without a load. A different B whose rounded chain fits 512 bytes needs a request context and vindex claim before its single arm64 guest load, followed by vindex add. Keep guest loads outside generation's 6 GB limit. Land only upon a gain, then address the other nineteen requests.
