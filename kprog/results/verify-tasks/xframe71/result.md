Production candidates, saved and unlanded:
93e048f409 — Rebuild x86 comparison spills from unchanged scalar operands.
13c8580951 — Check unchanged operands between each predicate spill and reload.
2fba750ce3 — Trace comparison predicates through delayed scalar spills.
Generation exit 0; 1400.8 s; matching source identity at start/end.
post-0s9h2j B differs from retained xframe67; emitted frame 880 -> 808 bytes; rounded chain 896 -> 832 bytes.
Separate retained-MIR diagnostic: 792-byte frame, rounded 800; 22 rematerialized comparison spills; layout exit 0.
Remaining emitted MIR: 30 ordinary + 71 spill cells, all eight bytes; instruction14 accesses r10-808.
Largest remaining cells: 213/212 (ordinary); 242/243/241 (spills). Full instruction and use-count evidence is committed.
Tetragon named cohort 0/33 -> 0/33; retained application 68/116 -> 68/116.
Tracee named cohort 0/19 -> 0/19; retained application 132/165 -> 132/165.
Zero claims, loads, new checker verdicts or landings. post-ule59I and post-vH7E0H were not regenerated.
Saved/dropped xframe70 at /workspaces/kprog-raw/worktrees-saved/kprog-xframe70-20261205T221018Z; worktree removed.
Compiler scratch removed; raw B, compressed MIR/source and logs retained. No running jobs.
Exact next step: restore the three saved commits in the next wt.sh task worktree, trace source types and reaching definitions for scalar spills242/243/241 using the retained emitted MIR, and implement only proven rematerialization or lifetime reuse. Regenerate post-0s9h2j; compare and measure actual B. It needs at least296 fewer storage bytes (37 eight-byte cells) for a512-byte frame. Load a changed eligible B once via claim; land only on a named-request gain.
Blocker: actual rounded chain832 >512 bytes.
