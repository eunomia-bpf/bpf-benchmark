# atetframe1 result

Completed the named offline frame-cause step. Combined the five requested predecessor patches in candidate 6f4f9e77784345b5b26070706a72782b42fa9a77; generated both representatives, compared each with bsame.py, checked auxiliary lifetimes and recorded the deepest slot's native values. The candidate remains unlanded because its frame is 672 bytes for each representative, above 512 bytes.

Counts: Tetragon named cohort accepted 0/16 before and 0/16 after; sixteen retained refused verdicts. Two newly generated candidate B objects; zero loads and zero claims. The other fourteen requests retain their earlier B and verdicts.

Saved production commit: 6f4f9e77784345b5b26070706a72782b42fa9a77 Preserve guarded arm64 scalar identity and end dead auxiliary lifetimes (two files, 31 additions and 2 deletions).
Saved patch directory: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe1-20261204T180013Z
Raw output: /workspaces/kprog-raw/atetframe1/

Exact next step: start a new task worktree, apply the saved candidate patch, and reduce live full-width helper-result spills around the argfilter_maps lookup pairs. Start from kprog/verifier_shaping.py (frame_allocation and reuse_frame_storage), kprog/arm64/micro-prog/generate_micro_sim_proofs.py, kprog/arm64/arm64_sim_local_bpf.h, candidate.patch, frame-origins.json and scalar-origins.json in this run's evidence.tar.gz. post-BZEDvA's deepest pre-allocation slot 518 holds native X0 from calls 0x1328 and 0x2f88; post-JJoagQ's slot 513 holds native X0 from 0x12d8 and 0x2f48 and also private Boolean values. Both become post-allocation slot 81 at -672. Preserve the full pointer values and source byte accesses. Existing scalar narrowing and further slot reuse each found zero changes. Generate changed B with the task's gen.py, compare using bsame.py, and use the shared index protocol for a first load once its frame fits.

Blocker to landing: both generated frames remain 672 bytes; there is no acceptance gain. Frame-origin evidence satisfies this session's explicit alternative completion condition.
Background generation/load/analysis jobs: none. No PID or expected finish time is pending. The task worktree was saved and removed.
