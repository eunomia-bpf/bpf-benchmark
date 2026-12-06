# xframe150 result: saved-tag binding width

Read the indexed predecessor verdicts without another claim or load.
B at dfce26ab13 for post-0s9h2j: refused, 16,777,217 processed,
first refusal B333343, frame 456+0 (rounded chain 480 bytes).
B at 5826641970 for post-0s9h2j: refused before state processing,
"last insn is not an exit or jmp", processed 0, no instruction index.
Its claim was reserved, one load completed, and add_exit is 0.
Both verdicts remain recorded with their generating commits.

Recovered worktree xframe149 contains 69a71c50c5 (saved POP lowering
chain), 5826641970 (eight-cell 32-bit saved-tag words), and new candidate
07df671165 (Match saved-tag helper bindings to 32-bit storage).
The new commit uses one typedef for the saved-tag array and the inline
helper pointer. The previous pointer declared 64-bit elements for a
32-bit array. All 225 focused tests pass. The new regression detects the
old binding in both volatile and ordinary modes: two expected failures.
Production delta +4/-3; regression +59; freeze evidence +2.
The translation follows design.md's faithful interpreter sentence.

Counts before -> after (supplied snapshot; candidate remains unlanded):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 549171 started 2026-12-06T22:55:00Z.
Estimated generation finish 23:02Z, compare/load finish 23:03Z.
Raw output: /workspaces/kprog-raw/xframe149/binding-fix/.
Expected outputs: generation.exit, generation.finished, bsame.log,
candidate-layout.json, load.json, verdicts/, pipeline.finished.
Generation alone uses a 6 GiB virtual-memory limit on CPUs 16-19;
the guest uses CPUs 12-15 and 16 GiB outside that limit.
The driver compares with retained B at 5826641970 using bsame.py,
stops on same, retained or busy, and loads only a reserved changed B once.
It checks the 512-byte rounded frame-chain bound and one-helper layout.

Exact next step: inspect binding-fix/generation.exit and load.json,
summarize the per-request verdict log with coordinator/tools/vlog.py,
and check add_exit without repeating the claim or load. If named gain,
land xframe149 with wt.sh land xframe149, then generate only the other
named requests still lacking retained acceptance from the recovered list.
If refused, preserve the indexed verdict and use the new B's instruction
evidence for the next measured group. If generation/layout error, fix that
cause before its first load. Worktree creation was 2026-12-06T22:37Z;
land or save/drop before its three-hour TTL (target 01:00Z on Dec 7).
No infrastructure blocker was observed. The running pipeline is the
remaining step. No timing or paper work was performed.
