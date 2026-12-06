# xframe153 result

B at d630d8db68 for post-0s9h2j is refused: 16,777,217 processed,
first refusal B328969, stack 464+0 bytes, rounded chain 480 bytes,
336,351 instruction slots and one .text helper. bsame.py reports different
against the retained B at 07df671165. load.py ran once: claim exit 1
(reserved), one ordinary checker load, index add exit 0. The checker
reached its processing limit. Every earlier verdict stays with its B.
Verification source commit: 42fcceacadeccb063f960d8a1beeaca6b036c403.
The shared and candidate verify_guest.py SHA256 match.

Counts before -> after (supplied snapshot; no new census or landing):
Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
No production change landed because this candidate has no named gain.

Source recovery in xframe153 produced commits:
- d1e2b1bef0: recover saved-cell candidate (b46335d7a1).
- 44bf7f7e38: preserve full-width saved-tag spills (d630d8db68).
- 74abdd6277: retain full-width spill regression (49205e0182).
These are recovery commits, with no new production transformation or
additional test run. The preceding receipt retains its 226 passing tests.
Both task worktrees were saved and dropped. The recovered chain is saved
under /workspaces/kprog-raw/worktrees-saved/kprog-xframe153-20261206T232928Z/;
predecessor source is saved under kprog-xframe152-20261206T232823Z/.

The single permitted diagnostic for this B is running from 23:27:55Z:
shell PID 627230, vng 627232, qemu 627260, CPUs 16-19, guest memory 16 GiB.
Expected finish about 23:31Z, based on the predecessor's diagnostic duration.
It records the full-run visits histogram and a rotating 1 GiB state capture;
this diagnostic does not replace the indexed refusal. Outputs stay under
/workspaces/kprog-raw/xframe153/diagnostic/: visits.tsv, full-state.log.gz,
terminal guest logs, exit, end.utc and finished.utc. Its run.sh compresses
the capture before writing finished.utc. No idle session is retained.

Exact next step: after diagnostic/finished.utc exists, inspect exit and run
python3 /workspaces/kprog-raw/xframe153/analyze.py once. BTF mappings are
already in btf.json. It checks all 16,777,217 visits, then writes
instruction-evidence.json and instruction-counts.json.gz and prints the
leading source groups. Read the leading group's instruction/state evidence,
restore 74abdd6277 in a fresh task worktree, change that measured group
while preserving P semantics and the <=512-byte rounded frame, then generate
post-0s9h2j, compare against the d630d8db68 B with bsame.py, claim and load
only a changed, newly reserved B once. Land on a named gain; then generate
only the other named requests still lacking a retained acceptance.
There is no infrastructure blocker. The active diagnostic is the remaining
step before the next measured production change.
