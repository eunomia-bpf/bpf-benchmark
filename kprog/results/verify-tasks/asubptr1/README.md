# Arm64 Tracee zero-test materialization

Snapshot 2026-12-05T06:10:27.219955+00:00. Candidate validation complete. Source at current-master generation: fa5d6077f7c8a8ee18d2d5df72b801273a660fb8. Candidate: e081171d41f7dd8c566a4afa249dce866f3fe648. Verification source identity is recorded for each row in the evidence files and the input-archive manifests.

Named cohort: Tracee accepted/refused before 0/7. Current-master regeneration: 0/7, seven generated and zero generation errors. Candidate statuses: {'refused': 7}. Application totals remain owned by the coordinator census.

The historical six return requests map B29393 to P 0x1364 cbz x24; post-zxouP5 maps B28574 to P 0x126c cbz x23. The checker has R1=0 and R3=map_value(task_info_map, off=120) before R1 -= R3. These are zero tests of materialized register values. Each evidence file records the reconstructed historical source instruction and the retained checker state. The current-master B encounters an earlier stack write beyond 512 bytes. Previous and current verdicts remain associated with their own B.

The 13-line candidate in kprog/verifier_shaping.py materializes full-width CBZ/CBNZ register values through an empty identity assembly expression before comparison. It reads the same register value and preserves P and branch behavior. W-form tests retain their lowering. Direct shaping checks cover full-width replacement, W-form preservation and idempotence. The standard checker and performance paths are unchanged. The commit follows design.md's faithful ISA interpreter specialization.

programs.tsv records every comparison, object, verdict log and source identity. The driver compares with bsame.py, claims before each first load, reuses indexed matches and adds each new observed verdict. Guest manifests bind inputs to verify-b, the retained kernel and load outputs. Raw objects, logs, scripts, request contexts and archives remain under /workspaces/kprog-raw/asubptr1/ and /workspaces/kprog-raw/asubptr1c/.

Next step: Fix the current stack-frame lowering before the historical zero-test location can receive a checker verdict; start at kprog/verifier_shaping.py frame_allocation/automatic and the B394 stack write in the retained logs.

Final continuation: all seven candidate verdicts are refused; {'one-changed-B-load': 6, 'retained-index': 1}. Spark transport was repaired before any candidate load. Current P/B/checker mappings are retained in post-*-stack.json.

Start with kprog/verifier_shaping.py:frame_allocation and reuse_frame_storage. The six return requests first decline at B394, P 0x194 ldrb w8,[x27,#4]; post-zxouP5 first declines at B184, P 0x90 stp xzr,xzr,[x20,#32]. All emit a stack store at fp-520. Preserve P while correcting the frame lowering, then generate only these still-refused requests; compare with bsame.py and claim/load each changed B once. Resume the zero-test candidate only after the earlier frame refusal is cleared.

Candidate patch saved at /workspaces/kprog-raw/worktrees-saved/kprog-asubptr1-20261205T061027Z/0001-Preserve-materialized-arm64-register-values-in-zero-.patch. Worktree removed after collecting all candidate verdicts.
