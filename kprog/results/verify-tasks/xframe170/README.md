xframe171 continued xframe170 and started the retained candidate's single whole-run diagnostic.
Candidate: 632b88c3a40e67d674f7fcab76a45f8941c0ca4c.
Request: post-0s9h2j. Retained verdict: refused at B49051 after 16,777,217
processed instructions; frame 448 B, rounded chain 448 B, 338,539 B slots.
The earlier 6d789e5e7a B remains refused at B48683 after 87,992 processed.

No production change, generation, bsame comparison, index claim, or ordinary
checker load was made. One diagnostic was started for the retained candidate.
The observer counts whole-run checker visits; rotating state output records
explicit value forms in its retained suffix. The indexed verdict stays as recorded.
Diagnostic verification source: 42fcceacadeccb063f960d8a1beeaca6b036c403.
Object and verification-reader hashes: diagnostic/identity.json in the raw directory.

All six inherited tracked files matched 632b88c3a4 exactly. Saved and dropped
worktree xframe170, with its uncommitted candidate chain saved at:
/workspaces/kprog-raw/worktrees-saved/kprog-xframe170-20261207T042453Z/.

Counts before -> after (supplied snapshot; no new census):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.

Background pipeline PID: 1116213; start 2026-12-07T04:24:09Z.
Expected finish approximately 04:40Z, subject to diagnostic duration.
Raw output: /workspaces/kprog-raw/xframe170/diagnostic/.
Completion markers: finished.utc, exit, analyze.exit.
Expected outputs: visits.tsv, histogram.json, full-state.log.gz, verdicts/.
The pipeline runs analyze.py after the guest, then compresses the state log.
The read-only observer and rotating-state library are existing retained binaries.

Exact next step: read completion markers and histogram.json, summarize the
three largest disjoint loop regions and the most explicit value forms at the
leading head, and distinguish whole-run counts from suffix-only value forms.
If analysis needs repair, rerun analysis over this capture without loading B.
Restore the saved candidate in a fresh task worktree on current master, then
implement the measured native-semantics-preserving convergence change with
frame at most 512 B. Generate only still-refused named requests, compare with
bsame.py, claim each changed B, load once, and land on a named gain.
Blocker: diagnostic output is pending. No infrastructure failure observed.
