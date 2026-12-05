Restored candidates, saved and unlanded:
6d2d76b972 — Rebuild x86 comparison spills from unchanged scalar operands (restores93e048f409).
5c1f3ca6bf — Check unchanged operands between each predicate spill and reload (restores13c8580951).
bebb021551 — Trace comparison predicates through delayed scalar spills (restores2fba750ce3).
Predecessor result.md was already committed at b39c2a46da; no duplicate receipt was needed.
No new production edits, generation, comparison, claims, loads, verdicts or landings.
Retained post-0s9h2j:808-byte frame,832-byte rounded chain.
Existing lifetime-reuse diagnostic:0 substitutions; llc layout exit0,808/832 bytes.
Interference:100 eligible cells,100 colors, all99 neighbors;99 live-out cells at bb.55666.
Traced all full-width store definitions for242/243/241 and245/244/246;80 sampled stores each for251/247; counted every access including partial widths.
Cells242/243/241 have varying scalar roots; exact CFG root-overwrite-before-reload witnesses are recorded. Cell242 also has two32-bit stores and one32-bit reload.
Source IR distinguishes i64 tag allocas%214/%215 from pointer allocas%216/%217; spill expressions carry ptrtoint/freeze/phi provenance.
Tetragon named0/33 ->0/33; retained application68/116 ->68/116.
Tracee named0/19 ->0/19; retained application132/165 ->132/165.
post-ule59I and post-vH7E0H were not regenerated. Counts retain census25.
Worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xframe72-20261205T223914Z.
Compiler scratch removed; raw evidence retained. No running jobs.
Exact next step: restore the three candidates; trace the99 live-out cells at bb.55666 to source definitions. Select comparison spills whose scalar operand survives in an unchanged frame cell, prove each reaching-store-to-reload lifetime including32-bit accesses, and extend rematerialization only for those proven cases. Then regenerate post-0s9h2j, compare with bsame.py, measure the actual rounded chain, claim/load a different B once only if<=512, and land on a named-request gain.
Blocker:832-byte chain>512; lifetime reuse proves no disjoint pair with the current conservative analysis. At least296 raw frame bytes still need removal.
