# Saved selection reconstruction continuation

Round76 continued the round75 candidate and measured evidence. The copyhelper69 worktree was saved and dropped at 2026-12-05T19:54:19Z, before its TTL. Its saved state is /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper69-20261205T195419Z.

Six candidate commits were restored in the existing copyhelper75 worktree, based on b89433827c. Conflict resolution retained master fold_zero_frame_storage and pack_byte_frame_storage alongside the candidate functions, retained capture-aware labels, and retained both sets of freeze evidence. The restored chain is:
- 425841821f5b7b342f94a88f6e57fc4699c3d834 Reconstruct saved selections before frame storage reuse
- 6c242a7d555c430bffc6b2e03bec115880b78f99 Preserve displacement-only stack comparison addresses
- be1de4c150b89ffc1bb8179489a4e66289e05757 Separate block-local helper output lifetimes before frame reuse
- 442a793d9faeb0e61248e399d81a0546586065fc Rematerialize affine spills before storage reuse
- e119a6a92fa346006396cca6d4a2eddd24e525b7 Narrow source-bounded comparison temporaries to operand width
- fb0f3ab738c059c903e366b60d79bf35d0c94e97 Preserve source-guarded spill intervals across callback writes

Candidate production diff from its base: kprog/verifier_shaping.py and kprog/x86/micro-prog/generate_micro_sim_proofs.py, +963/-19; freeze evidence +7. Python compilation and git diff --check pass. The candidate remains unlanded.

Retained verdict source a791050cb3: post-fg2gAp refused at B128610, stack write offset -520, processed 212176, recorded stack depth 504 B. post-vGBOlO reuses that indexed verdict, with zero further loads. Instruction evidence is /workspaces/kprog-raw/copyhelper75/checker-evidence.txt; three out-of-frame access sites and snapshot341 references are in stack-access-summary.json and deep-slot.json. Earlier machine probes measured 65 frame cells and a 520 B selected frame; early-selection-probe.log records the snapshot341 reconstruction and a 520 B frame. These measurements stay with their original candidates.

Inherited retained counts before -> after (accepted/total; no new census):
- copy/fill: 33/43 -> 33/43
- x86 Tracee: 7/8 -> 7/8
- x86 Tetragon: 0/2 -> 0/2
- arm64 Tracee: 26/31 -> 26/31
- arm64 Tetragon: 0/2 -> 0/2

Pipeline PID163074 started approximately 19:56:45Z; expected completion approximately 20:12Z. It generates the two named requests from 425841821f using this worktree's gen.py on CPUs8-19, one generation process under 6 GB, then compares each B with round74 using bsame.py. The driver stops at same or retained-index, defers busy claims, and claim/load/add handles each new B once. Guest loads run outside the generation memory limit. No new verdict existed when this receipt was written.

Raw files: /workspaces/kprog-raw/copyhelper75/{continuation.json,restored-candidate-commits.txt,pipeline.sh,pipeline.log,pipeline.pid,load_ready.py,gen-x86/,load-decisions-post-*.json,loads-post-*/}. Scratch: /var/tmp/kprog-tmp/copyhelper75. Worktree: /var/tmp/kprog-worktrees/kprog-copyhelper75, created 19:50Z, TTL approximately 22:50Z. The verification source is pinned to candidate425841821f and the driver records verify-source.txt before loading.

Exact next step: read pipeline.log and gen-x86/*/gen.json; read the per-request decisions/results and summarize actual checker logs with coordinator/tools/vlog.py. If the named requests gain, land with wt.sh land copyhelper75 and commit their verdict receipt. Otherwise continue from the first new refusal. For another stack-frame refusal, start with deep-slot.json, early_selection_probe.py and the new generated frame layout; preserve the source-derived selector when removing its snapshot. If only generation remains active, retain PID163074 and these paths without starting another pipeline. Remove compiler scratch when its consuming step ends.
