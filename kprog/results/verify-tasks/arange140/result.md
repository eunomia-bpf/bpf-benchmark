Completed the refusal-evidence endpoint. Three collected first-load verdicts for B at 28dd46957a are indexed as refused; post-pzCbRM reuses post-fSeJSO's identical key. No new load or generation, no production landing, no running background job.

Candidate commits retained, unlanded:
- ef901cabe7 — Preserve native copy bounds in exact counted-loop lowering.
- 28dd46957a — Keep discarded-register forms outside counted copy matching.

Counts before -> after: Tetragon cohort 0/17 -> 0/17; Tracee cohort 1/6 -> 1/6. Census reference arm64 263/349 (no refresh).

Evidence: post-3JT6pR and post-7d0EC6 stop at B17531 / P0x944 after 16777217 processed instructions, stack 488. post-fSeJSO (also post-pzCbRM) stops at B40206 / P0x389c after 285390 instructions, stack 432. The byte store combines two independently bounded 0..16383 offsets plus fixed 144, exceeding map value size 25632. Candidate-source rendering matches all neighboring retained BTF source lines. The loop at P0x3870 is already counted; its exit induction value is the next measured location to address.

Exact next step: restore both candidate commits in a new task worktree, express the native copy loop's exact exit induction registers and final comparison from N=max(1,length/8) after the numeric iterator, preserving native effects and flags. Check lengths 0..4095 and negative matcher inputs; generate only still-refused named requests, compare retained B, claim and load each different B once; land on a named gain. For the processing-limit pair, obtain one permitted diagnostic histogram of the current B before choosing a further change. Expand the remaining cohort and aframe175 groups only after a named gain and landing.

Blockers: named requests remain refused; the candidate has no measured acceptance gain. Collection and indexing are complete. Worktree saved to /workspaces/kprog-raw/worktrees-saved/kprog-arange140-20261206T154710Z and removed.
