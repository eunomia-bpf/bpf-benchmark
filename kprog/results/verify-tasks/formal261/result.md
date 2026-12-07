Completed the provenance-evidence endpoint for post-l8qdMM; no production change this session.
Saved candidate e4e35099de — Retain entry-relative metadata offsets during REP stores.
Saved candidate 1c649b5236 — Cover REP STOS stack-cell progression and zero counts.
Saved candidate 54db6badc5 — Preserve entry-relative stack cells during REP writeback.
Saved candidate ca5d2ea841 — Record REP stack-cell representation and open writeback repair.
Candidates remain unlanded; formal260 worktree saved and dropped.
Saved path: /workspaces/kprog-raw/worktrees-saved/kprog-formal260-20261207T021318Z/.
REP map-cell provenance: provenance.md and provenance-excerpts.txt give source, IR, bytecode and recorded-checker line numbers.
The indexed refusal path erases the map representative at B3698 for a later indexed four-byte store (generated P0x7c7), before the B3891 map argument.
REP destination indexes [216,320) exclude map cell 24 at index 192.
The earlier transfer B3066-B3068 widens the copy length to [24,252]. Evidence records the native high-nibble guard and byte-lane reconstruction, without assigning a source-semantic verdict.
bsame: candidate differs from retained accepted B; candidate is same as the already refused formal259 B and formal260 pre-correction B.
vindex lookup: retained refusal from formal259, 5849 processed, 272-byte stack. New generations 0; new loads 0.
Focused checks retained from unchanged e4e35099de source: MOVS full frame 665600 PASS (332800 overlap/alias), STOS 650 PASS, handler 67 PASS, specialization 566 PASS.
The missing reference step completed here: REP MOVS/STOS 1360 CPU cases, 80 restart faults, 2150 full-state transitions PASS.
Retained accepted cohort counts before -> after: OTel 1/1 -> 1/1; Tracee 4/4 -> 4/4.
Candidate cohort before -> after: OTel 1/1 -> 1/1; Tracee 3/4 -> 3/4.
Proof modules/theorems before -> after: Cilium 571/4798 -> 571/4798; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. Scoped O1/O2/O4 4/1/1 -> 4/1/1.
Exact next step: inspect the byte producer generated P0x6d0, high-nibble guard P0x6d7/P0x6da, and reconstruction kprog/verifier_shaping.py:1457-1479. Prove which native interval survives the guard; preserve it during lowering if the relation is lost. Keep overlapping-store invalidation. Compare a changed post-l8qdMM B, claim, then load it once; land only when all five requests meet the task's acceptance condition.
Blocker to landing: post-l8qdMM candidate remains refused. Source-input feasibility of the recorded abstract overlap remains unresolved.
make check was not started because landing did not occur. No background PIDs remain; reference PID 904412 finished.
Raw output: /workspaces/kprog-raw/formal260/; provenance intermediates: /var/tmp/kprog-tmp/formal260/.
