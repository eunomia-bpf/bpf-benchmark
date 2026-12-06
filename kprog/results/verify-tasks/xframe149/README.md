# Saved-tag word separation, xframe149

B at dfce26ab13 for post-0s9h2j is refused: 16,777,217 processed,
first refusal B333343, frame 456+0, rounded chain 480 bytes, one .text helper.
The original load completed one claim (reserved) and index add (exit 0).
This session read that verdict without repeating its claim or normal load.

One permitted diagnostic captured all 16,777,217 visits, with zero probe
read failures and zero out-of-range indices. Leading direct source group:
POP at BTF line 5823, 1,139,105 visits; B333096-B333102 each 91,475.
POP lines 5811 and 5809 contribute 977,080 and 635,102 visits.
Their tag extraction reads the same packed word. Line-zero visits (3,232,194)
stay unattributed. The diagnostic retains the indexed refusal.
Full capture: /workspaces/kprog-raw/xframe149/diagnostic/full-state.log.gz.

Recovered chain on current master: 69a71c50c5 (6a47b8e9f4, 02b8616c2d,
df71abf9ba, dfce26ab13). Candidate 5826641970 stores eight saved tags per
32-bit word, with consistent access and prefix-retirement boundaries.
Each four-bit tag, saved pointer, raw native byte and POP result is preserved.
No runtime check is added. All 224 focused tests pass, including 491,520
saved-cell cases; prefix tests cover eight-cell boundaries and signed SP extremes.
Candidate production delta +12/-12; boundary test delta +4/-2.

Counts before -> after (supplied snapshot; no new census or landing):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Pipeline PID 527229 started 2026-12-06T22:42:48Z.
Generation estimate 22:49:10Z; comparison/load estimate 22:50:00Z.
Outputs: /workspaces/kprog-raw/xframe149/generation.exit, bsame.log,
candidate-layout.json, load.json, verdicts/ and pipeline.finished.
Generation alone has the 6 GiB limit on CPUs 16-19; guest loads use
CPUs 12-15 and 16 GiB outside that limit. The driver compares with the
retained xframe148 B before claiming, and stops on same, retained or busy.
Reserved permits one load and index add. It checks a rounded chain <=512
bytes and at most one .text helper before claiming.

Exact next step: inspect generation.exit and load.json; summarize the verdict
with coordinator/tools/vlog.py and check add_exit without another claim/load.
On a named gain land xframe149 with wt.sh land, then generate only the other
named requests still refused from the recovered list. On refusal, retain its
indexed verdict and diagnose the next measured instruction group once.
On generation/layout failure, fix that cause before the first load.
Candidate source remains at /var/tmp/kprog-worktrees/kprog-xframe149;
land or save/drop within its three-hour lifetime, targeting 01:00Z on Dec 7.
xframe148 was saved and dropped. Current generation scratch remains in use.
No infrastructure blocker is recorded. The pipeline is the remaining step.


## Continuation xframe150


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
