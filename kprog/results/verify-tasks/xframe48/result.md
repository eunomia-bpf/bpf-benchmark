# Direct x86 frame-cell reuse

Recorded 2026-12-05T08:38:13.404672+00:00.

Candidate 217692fee6f9ac2003cf83d47d5d80a1466d34c9: Reuse direct private frame cells during x86 MIR lowering. Production candidate: 173 additions and 47 deletions in two files; 3 additions connect x86 lowering to the existing storage-reuse pass. The remaining lines apply the saved tagged-lifetime and wide-first allocation candidate. The private binding pointee retains its volatile qualifier. Candidate is committed in the task worktree and has not landed.

Design sentence: specialize the faithful ISA interpreter and submit the generated program to the standard checker.

The promoted 4d707a1093 generation recorded timeout 7200 s for both pilots, each after 7200.1 seconds. These are generation errors, with no generated B or checker verdict. Removing the private binding qualifier preceded these errors; no causal compiler profile was retained.

Slot evidence from retained dfe478ba87 MIR:
- Tracee post-MtIuQx: 83 slots, 631 declared bytes, 81 direct-only slots; address-referenced slots 0 (8 B) and 2 (1 B). Retained B frame 648 B.
- Tetragon post-6yvtCV: 91 slots, 728 declared bytes, 90 direct-only slots; address-referenced slot 0 (8 B). Retained B frame 728 B.
- Prior best frames from the task prompt remain Tracee 628 B and Tetragon 720 B.
- x86 automatic MIR shaping did not invoke reuse_frame_storage; arm64 already did. The candidate invokes it after scalar narrowing and records reused cells in lowering metadata. The pass excludes address-referenced cells from reuse.
- Full per-slot records: /workspaces/kprog-raw/xframe48/post-MtIuQx-slots.json and post-6yvtCV-slots.json.

Validation: 32 storage-reuse paths preserve read and volatile sequences; 16 definition-web paths preserve reads. Python compilation and diff checks pass.

Scoped accepted counts: Tracee 0/1 -> 0/1; Tetragon 0/1 -> 0/1. New B generation is pending; zero loads in this session.

Background generation PID 636475; started 2026-12-05T08:36:06+00:00; estimated finish 2026-12-05T09:06:06+00:00 from prior generation durations. Both named pilots use the committed worktree gen.py on CPUs 8-11, two workers, 6 GB limit on generation only. Output: /workspaces/kprog-raw/xframe48/gen/; log generate.log; completion marker generate.exit; rebuildable intermediates /var/tmp/kprog-tmp/xframe48/.

Exact next step: preserve this worktree while generation runs. When generate.exit exists, inspect each gen/*/gen.json and summarize any generation log without dumping IR. Run python3 /workspaces/kprog-raw/xframe48/measure.py gen; it measures direct R10 frame access and runs bsame against retained xframe46 B. Then run python3 /workspaces/kprog-raw/xframe48/load-pilots.py gen outside any generation memory limit. The helper gates frame > 512 B, compares with the latest verdict-index B, reuses same-B verdicts, claims each changed B, loads it once and adds its verdict. Read loads-gen/decisions/*.json and vlog-summary.tsv. Land with wt.sh land xframe48 on a named-request gain. Otherwise retain slot evidence and drop with wt.sh drop xframe48 after this step finishes. Remove only this task's compiler intermediates after their use ends.

Blocker: generation has not completed. No checker verdict or landing is claimed. The session ends under the no-wait rule.
