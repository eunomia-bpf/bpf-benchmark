agenerr176: measured iterator-head state recorded; no production change

Production commits: none. Restored 15d6b6141f for inspection; saved/dropped worktree at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr176-20261207T154728Z.

Three heaviest iterator heads: B55133/P0x4938 112 call records, B56162/P0x4a54 110, B54143/P0x481c 108. Within-reference changes: R0/R6/R9, fp-8/fp-192, and fp-360 at the first head or fp-64 at the other two. R6 byte zero -> [1,255]; R9 index zero -> [1,4094]. Remaining-length fp-320 varies across entries, not within a reference. Full differing values and source mappings: kprog/results/verify-tasks/agenerr176/loop-head-evidence.json.

B at 15d6b6141f retains processing-limit refusal, processed 16777217, first reported B52235/P0x45e0, total_states 1466063, peak 37418, rounded frame sum 416 B. Zero generation, comparison, claims or loads this task.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.

NEXT: restore 15d6b6141f in a continuation worktree and implement scoped generic-copy byte output in append_bounded_copy. Establish backedge liveness for x18/x17/NZCV, preserve all exit values and ordered accesses, run semantic tests, generate only post-xKDiTz, bsame compare, frame accounting, claim/load a changed B once, and land on gain or record verdict/save/drop.

Blockers: none external. Diagnostic completion condition reached; production lowering and its first verdict remain next. Background jobs: none.

Receipt commit: bce2a4b56fb36fa90a3edef87ffd26a3f56507b7 Record Tracee iterator-head value and stack differences.
