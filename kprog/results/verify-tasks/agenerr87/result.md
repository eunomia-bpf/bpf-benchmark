Candidate 2d172060ec — Preserve joined arm64 equality comparisons across register moves (unlanded).
Tracee retained cohort 2/3 -> 2/3; post-xKDiTz retained acceptance 0/1 -> 0/1; new verdict pending.
Compared with c125074413, the only new production line adds EQ/NE to existing CMP/MOV/branch fusion.
Comparison macro: 198084 passing cases; bounded fill: 16384; actual-emitter/incoming-edge checks passed.
Generation running under 6 GiB; only post-xKDiTz selected. Spark worker submitted by agenerr87-001 (relay exit 0).
PIDs: generation 358180; pipeline 359530; transfer 358549; finalizer 361065.
Expected: generation then one comparison/claim and at most one changed-B load; result typically within 10 minutes after generation.
Outputs: /workspaces/kprog-raw/agenerr87/records.json, pipeline.done, finalize.done, receipt-commit.log; errors finalize.error or pipeline.log.
Next: the active pipeline compares/claims/packages/loads/records the B; finalizer lands on named gain, otherwise saves/drops, commits the receipt, and updates this result.
Continuation: read result.md and finalize.done; if finalizer stopped, inspect finalize.error and resume the recorded step without another load of an indexed B.
Blockers: no observed blocker; generation and first-load workflow active.
