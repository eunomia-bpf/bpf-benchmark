# Scalar PUSH range diagnosis, 2026-12-02

The retained vfscalar18 context trace keeps the SETE result at 0 or 1 through
its first MOVZX. A later native-call iteration reloads the saved scalar from
`.bss.kprog_stack` at B6761 and restores it through B7105/B7029. The later
MOVZX at B2664 then has range 0 through 255, followed by XOR 9 and the
policy_stats maximum-offset refusal at B7384. range-trace.txt contains these
existing trace lines. native-push.txt shows do_action saving RBP, the caller's
boolean register, before assigning EBP from R8D.

edit.py prepares the inherited context candidate plus saved representatives
for every full-width native PUSH. Its matching POP already restores scalar
representatives with the scalar tag. This candidate's generation and loads
remain pending. window.sh contains the affected-program, Tetragon and
388-program sequence and restores its source paths on a failed check.
check.py uses the latest committed vfsmall17 rotate census when present.
The preparation scripts pass Python parsing and shell syntax checks.

The exclusive generator lock remained with the active vfsmall17 rotate job,
which was generating the Tetragon application when this task handed off.
dependency.txt records its process and phase. This task's queued waiter was
stopped before acquiring the lock; its want file was removed. The active
owner continues. This task performed zero newly submitted stock-checker loads
and applied zero generator edits.

counts.tsv retains vfsmall13's 388-program census, 95 accepted, in both
columns. These are retained counts, with no new census measurement from this
task. The source and verification-tool commits are recorded separately.
Raw waiting-job state remains under
/workspaces/kprog-raw/verify-fix-scalar19-context-20261202.

Next: after the active generator window closes, run window.sh to test the
scalar PUSH candidate. Use newly generated B for its affected program, then
its application and all 388 after acceptance. Continue filter_arg frame work
from vfsmall17 and vfscalar18 receipts after the range result.
