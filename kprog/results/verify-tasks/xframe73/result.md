Candidates committed and unlanded:
765b40e747 — Rebuild x86 comparison spills from unchanged scalar operands (restored).
3849fe12a4 — Check unchanged operands between each predicate spill and reload (restored).
a101414dc1 — Trace comparison predicates through delayed scalar spills (restored).
9699135a15 — Reconstruct comparison lifetimes from unchanged frame snapshots.
76e3eae542 — Bound snapshot preservation on both sides of the defining comparison.
14 focused unit tests pass at76e3eae542.
Traced all99 peak cells:29,279 stores;45 cells have32-bit accesses;23,497 peak reaching store/entry definitions.
Two proven snapshot lifetimes:cell314 at bb.190480 -> bb.190598, root310;cell319 at bb.188127 -> bb.188267, root314.
Retained post-0s9h2j frame808 B, rounded chain832 B; new measurement pending.
Tetragon named0/33 ->0/33; retained application68/116 ->68/116.
Tracee named0/19 ->0/19; retained application132/165 ->132/165.
No claims, loads, verdicts or landings. post-ule59I and post-vH7E0H were not regenerated.
Generation PID55912; generation.log/generation.exit/generation.finished under /workspaces/kprog-raw/xframe73/.
Dependent comparison and measurement PID60011; finish.log/finish.exit/measurement.json/bsame.log in the same directory.
Expected finish around2026-12-05T23:05Z; check job output before continuing.
Active worktree /var/tmp/kprog-worktrees/kprog-xframe73; source76e3eae542; created around22:39Z, TTL deadline01:39Z.
Exact next step: read generation and measurement results; compare changed B using the recorded bsame result. If rounded chain<=512, claim and load once outside the6 GB generation limit, then add the verdict. Land on a named gain. If still>512, save/drop candidates, record the actual frame and substitutions, clean compiler scratch and commit the completed receipt.
Current blocker:the retained832-byte chain exceeds512 bytes; the candidate's new frame and B comparison are pending.
Raw instruction records, proof scripts and generation drivers retained; receipt kprog/results/verify-tasks/xframe73/.
