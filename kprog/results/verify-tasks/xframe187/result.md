xframe187: base-relative stack-address candidate committed; first verdict pending.

Production candidate (unlanded):
548e2a8fd9 — Preserve base-relative intervals when materializing native stack addresses
Includes inherited 6ae8357ea1, e957b3d3e5, 285dd1eb2a, a37a53fdeb, b7833fd6c2.

B at b7833fd6c2: refused B39237 / P0x1553 helper call, argument P0x154e,
63,298 processed, frame 464 B, rounded chain 480 B. bsame different;
claim reserved, loaded once, verdict added. This load was not repeated.
Earlier B at 9ad9266375: refused B37671 / P0x154e, 63,430 processed.
The measured offsets are now correctly bounded at -180 and -164;
the helper consumes a pointer formed from arena end plus negative offset.
The candidate forms the same address from arena base plus indices 68/84.
Five LEA tests, six copy-count tests, nine private-store cases and one
compiled address test covering ten native values passed.

Tetragon named 0/33 -> 0/33; application 68/116 -> 68/116.
Tracee named 0/19 -> 0/19; application 132/165 -> 132/165.
Counts retain the supplied snapshot; no census or candidate verdict yet.

Pipeline PID 1464511; generation PID 1464513, started 2026-12-07T11:18:20Z.
Expected finish approximately 2026-12-07T11:33Z.
Raw output: /workspaces/kprog-raw/xframe187/.
Worktree: /var/tmp/kprog-worktrees/kprog-xframe187; TTL before 14:16Z.
Previous xframe186 worktree saved and dropped at 11:16Z.
Next: read generation.exit, load.exit, load.json and candidate-layout.json.
The existing driver already compares, claims and loads once; do not repeat.
On acceptance land with wt.sh land xframe187; freeze rows are committed.
On refusal record its first instruction, native mapping and processed count,
then save/drop the candidate and change the next measured value in a new task.
On frame above 512 B record frames and keep B unloaded.
Remove compiler intermediates when the consuming step ends; keep raw logs.
Blocker: generation and the first candidate verdict are running.
