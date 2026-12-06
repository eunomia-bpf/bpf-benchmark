# Immutable frame definitions

Candidate commits:
- b7e7d46208 Reuse discriminator frame cells with saturation ordering (restores 4a2155af77 on current master).
- 0f1b358e2d Rematerialize identical immutable frame definitions (production candidate; 31 additions, 26 deletions).
Tracee post-LSEu4v named cohort: before 0 accepted / 1 refused; retained after 0 accepted / 1 refused; candidate verdict pending. Application totals belong to census.
Retained B digest: 2719271b673151983841ceefae9555ed6166a67306b70d9294f9c4cd34737c40. Index task xlsframe77 records one refusal; this session performs no repeated claim or load of it.
Retained first refusal: B3, processed 4; generated entry-frame initialization writes an eight-byte cell at offset -528 before P begins, so it has no individual P instruction. Measured rounded call-chain frame: 576 bytes.
Measured retained-MIR cause: the 399-cell interference graph contains a 44-cell clique of eight-byte cells, totaling 352 bytes. Existing coloring and 64 alternate saturation orders each allocate 352 bytes. This lower bound applies to this offline retained MIR, not the newly generated B. The clique contains 23 original default cells and 21 fresh scalar-layout cells.
Next measured lowering change: rematerialize a private spill when all stores define the same immutable immediate or address, and every entry path to a load executes a store. Eleven focused cases pass; differing values, missing initialization and volatile access retain frame storage.
Production landed: no; generation pending.
Background PIDs: generation 124273; candidate measurement 124567; finish pipeline 125078. Started 2026-12-06T11:22:51Z; expected completion around 2026-12-06T11:45Z (not a deadline).
Expected outputs: /workspaces/kprog-raw/xlsframe83/gen/*/gen.json; candidate-measurements.json; rematerialized-1.json; pipeline-status.json; frames.log; bsame.log; summary.log; verdicts/ when a first load is needed; receipt-commit.log.
Exact next step: let finish.py complete the missing generation, compare with xlsframe82 B using bsame.py, and load only changed unindexed B once. It checks vindex claim (0 retained, 1 reserved, 3 busy), durably adds an actual verdict, summarizes with vlog.py, lands with wt.sh on a named gain, otherwise saves and drops the worktree, then commits the final receipt and overwrites coordinator/cx/xlsframe83/result.md. If the pipeline stops, inspect pipeline-status.json and the existing comparison, claim, and verdict files first; continue only its missing step without repeating a claim or load. If B stays refused, use the candidate rematerialization report and clique-origin.json to target the simultaneous frame lifetimes rather than another coloring order.
Blockers: candidate generation and its first verdict are unfinished.
Raw evidence: /workspaces/kprog-raw/xlsframe83.
