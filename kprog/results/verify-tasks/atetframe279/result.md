atetframe279: preserve the native word-copy index at iterator exit.

Commits:
b76f93623c — Retain source interval and ordered-copy continuation (saved 1f185643f8 dependencies; 16 source/test/evidence files).
df7cce5ecc — Preserve the native word-copy index at iterator exit (12 production additions/one deletion; 16 focused test additions).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Recorded predecessor B at 1f185643f8: refused after 759302 instructions at B56853 / P0x1a04, frame 472 B. The byte-copy tail receives a full 32-bit index at the numeric iterator exit. This follows the earlier processing-limit record at B21395 / P0x195c (16777217 processed instructions); both records are kept.
Measured source invariant: all four contexts establish W1 <= 4096 at P0x1980. Both native word-copy result registers equal max(8, W1 rounded down to eight). The continuation reconstructs those exact final values after the numeric iterator; its finite mask removes only high bits the established source interval makes zero. Ordered memory operations, overlap behavior, source conditions and compare flags remain native.
Validation: 10 focused tests pass, including 32776 executable ordered-overlap/register/flag cases and all exit-index values through the 4096 endpoint. The predecessor B received no new claim or load.

State: generation-and-completion-running; error: None.
Source commit: df7cce5ecc032e2e4a1f6e416a2809f156a11531.
Candidate frame: pending B; instructions: pending.
Comparison summary: [].
Candidate verdict: pending.
Candidate instruction evidence: {}.
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.

Exact next step: Read complete.json when the completion process exits. It measures the frame, compares B with bsame.py, reserves and loads each changed B once in a 16 GiB Spark guest, records its verdict, then lands acceptance or saves and drops the candidate. Finish only a missing step.
Background PIDs recorded at launch: {"generate": "1232339", "completion": "1234538"}. Outputs: /workspaces/kprog-raw/atetframe279. Generation started 2026-12-07T06:16:55.880487+00:00; expected within ten minutes, then one Spark load within 5–15 minutes of dispatch. Completion deadline: 35 minutes after launch. A completed state means those generation/completion processes have exited; the transfer server is stopped after collection.
Task worktree: /var/tmp/kprog-worktrees/kprog-atetframe279; completion lands or saves and removes it. Generation alone has a 6 GiB limit; guest memory is 16 GiB. Transfer port: 57279; driver uses the current pod address.
Blockers: no landed acceptance for the named request; see the exact next step.
