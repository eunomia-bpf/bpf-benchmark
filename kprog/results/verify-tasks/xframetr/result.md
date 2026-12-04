# Completed Tracee frame cohort pass

Completed 2026-12-04T06:08:35.120164+00:00. Pinned landed generator source `0a8a2de82dd8a611dbafece6fdddde0a53c17592`; verification source and loader/kernel hashes are in `verification-identity.json`.
Tracee named cohort: 0 accepted / 28 refused before; 14 accepted / 14 refused after; 0 generation errors and 0 pending decisions.
Production changes: 0 lines. All 28 generated requests retain their original native-object hashes. Every changed B uses the shared claim/add protocol; completed verdicts and old B identities remain in `programs.tsv`.

Remaining stack first refusals (6): post-0Zd0KG, post-7vL5se, post-AkiUJ2, post-LYc4yz, post-fBBMk9, post-p5bwh4.
Remaining displaced-context first refusals (5): post-4ZLWnI, post-Hj0Glo, post-KQGAIV, post-YJ8DaN, post-t7hfL4.
Remaining scalar-pointer first refusals (2): post-XmfnDb, post-XxEgoz.
Remaining processed-instruction-limit first refusals (1): post-gsRvro.
The first error, B index, processed instructions, deepest direct R10 offset and local branch/register evidence are in `frame-causes.tsv` and `frame-causes-excerpts.txt`.

Exact next step: check the current landing status of the existing xframe tag-guarded lifetime candidate `a319524086` before changing the same macros. Start from `/workspaces/kprog-raw/xframe23/lifetimes24-source.json`, `/workspaces/kprog-raw/xframe23/lifetimes24.patch`, and `kprog/verifier_range_shaping.h` (`X86_SIM_L_SV_DECLARE`, `X86_SIM_L_SV_CLEAR_ONE`, `X86_SIM_L_SV_READ_ONE`), then `kprog/x86/x86_sim_inline.h` and `kprog/verifier_shaping.py` (`reuse_frame_storage`, `frame_allocation`). Preserve any active owner's work. Pilot the remaining stack requests using that landed or owner-controlled source, compare against this pass's B, and claim/load only different B once. The context, scalar-pointer and processed-instruction-limit requests retain their first refusals as separate problems.

The named pinned-source observation step is complete. A new frame fix remains with the existing xframe owner; this task does not duplicate that implementation. Generation and observation jobs have finished; no background task from this run remains active. The unchanged xframetr worktree was saved and dropped after all jobs finished.
