# Result

Saved unlanded production candidates:
- 9388121353 Preserve both stages of arm64 pairwise counting loops.
- ab14214928033927d6d30247ce49777f8f045aa1 Use the arm64 register-width expression for pairwise backedges.

Production +46/-14; freeze openings +3; twelve focused structural checks passed. Tracee named cohort: generation 3/3 -> 3/3; acceptance 0/3 -> 0/3. Three different B, three first-load claims, three actual loads, three durable indexed refusals. B5275 for post-BYpc61/post-JKA8lH; B8531 for post-xKDiTz. Each is a byte load from a 64-byte file_write_path value at a possible offset 64. Counts and source association are in this receipt.

Exact next step: recover the saved ab14214928033927d6d30247ce49777f8f045aa1 patch in a fresh task worktree and preserve the first-stage bound-exit interval refinement through emission before the native offset-two load. Begin with kprog/verifier_shaping.py:arm64_counted_region_plan, the 0xcf4/0xcf8 bound comparison/branch, instruction-evidence.json here, and /workspaces/kprog-raw/agenerr5/candidate/*/trusted_arm64.proof.o. The counter is 2 * iterator, range 0..62; the path reaching the offset-two load needs the bound-exit relation. The native comparison and its live flags are part of the semantics. The recorded refusal is the exact boundary reached by this candidate; inspect how the compiler carries the relation into pointer intervals. Only the still-refused named requests need a subsequent candidate comparison and first-load verdict.

Blocker: no named acceptance gain at this candidate; interval-refinement work remains. No background generation or loads remain, and there is no pending first-load claim from this task. The server stopped. Compiler intermediates were removed after collection. Candidate recovery: /workspaces/kprog-raw/agenerr5/candidate.patch and drop.log.
