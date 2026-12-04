# Guest verification output association

Production commit: `42fcceacadeccb063f960d8a1beeaca6b036c403` (master, pushed). This is the kprog/verify source used by the focused unit runs. The guest runner reserves its output directory with exclusive file creation before starting workers. Existing JSON results, compressed logs, a prior invocation marker, and duplicate request keys cause an explicit error before any maps or programs are loaded. Each invocation uses a fresh output directory, including a retry after interruption.

The production change adds 17 lines and removes 2 in verify_guest.py. The 72-line check.py uses unit B byte fixtures and a subprocess loader double: it is an output-association check with zero kernel loads. A first invocation records the first unit B digest; changing B and reusing the directory fails and preserves the first log; a fresh directory records the second digest. Legacy JSON and orphan logs, interrupted invocation, simultaneous writers, and duplicate requests also pass. check.log retains all six check summaries. The existing inner-map directory is compatible because only top-level result files are checked.

Design conformance: design.md says the eBPF artifact is never executed and is only what the verifier analyzes. The change preserves the association between that artifact and its recorded analysis. The dated freeze-open.tsv row records this task's authorized verification-tool fix.

## Historical association audit

The index snapshot has 4,661 rows. Its final 37 appended rows are exactly the entries with retained log times at or after the copyhelper19 receipt 52c3a178be (2026-12-04T12:13:13Z), through 2026-12-04T14:03:10.829963Z. This is the explicit closeout snapshot; later concurrent additions belong to subsequent work. Tasks: copyhelper19 22, copyhelper21 5, mirspill4 1, copyhelper22 1, arefresh 3, copyhelper23 4, aregen 1.

All 37 canonical B/context identities match their index keys; all 37 result JSON records agree on request, application and verdict. For 36 transferred inputs, the packaged B SHA-256 matches the retained object and manifest. The input archives also match the indexed maps, globals, inner shapes, selected program, program type, attach fields and verify-b binary identity. The local mirspill4 post-TNNfTY record matches its retained per-program load plan, job, context and index-add receipt.

Across the retained logs, 900,796 instruction observations match object opcodes and the inspected scalar operands; 131,469 logged branch offsets match. No identical decompressed log is associated with a different B of the same request. No additional mismatched association was found. These are association checks of retained material; zero programs were regenerated or loaded and zero index entries were changed. The earlier candidate3 corrections remain in the copyhelper19 receipt.

The complete selected rows and per-record audit evidence are in audit-input.json.gz and audit-results.json.gz. audit.py and audit_inputs.py reproduce the read-only audit using the retained raw files under /workspaces/kprog-raw/vguest/. summary.json identifies the snapshot and cutoff. The full snapshot stays at that raw path.

## Application counts

application-counts.tsv copies the latest retained census receipts as this tool task's before/after snapshot. x86 accepted: BCC 25/25, Cilium 59/64, Katran 1/1, OTel 12/14, Tetragon 66/116, Tracee 123/165; total 286/385 before and after. arm64 accepted: BCC 23/23, Cilium 27/27, Katran 1/1, OTel 6/6, Tetragon 66/114, Tracee 98/154; total 221/325 before and after. Later task gains remain with their own receipts; this task changes no application verdict.

## Next step

This task is complete. Existing callers use a fresh output directory for each invocation; old directories remain retained evidence. The next ordinary per-program first load uses the landed verification-tool commit and the existing vindex claim/add protocol. There are no remaining blockers, worktrees, background jobs, or pending loads from this task.
