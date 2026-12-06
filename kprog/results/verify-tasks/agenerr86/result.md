Production candidate: c12507441306d5a984643b216c66c0be208af887 — Preserve a fixed bounded iterator for shared arm64 fills; unlanded, saved/dropped.
Prior receipt commits: b5fd476b4680 — static recurrence/checks; a743c0594558 — changed B and first-load reservation.
Tracee named cohort 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Static evidence: 5,201 native instructions, nineteen W22 recurrence sites, six common-fill entry edges including P+0x4ba8; W22 live after fill, W2 <= 4095.
Checks: 16,384 helper comparisons; Python compilation and diff checks passed. Tag loads preserved.
One generation, one bsame different comparison, one reserved claim, one changed-B Spark load, one index add; zero repeat loads or diagnostic captures.
B at c125074413 refused: processed 16,777,217; first refusal B18978; frame 280 bytes. B at f90d6ed796 retains its earlier refusal.
New cutoff B18978-B18991 is the 16385-position consumed-capacity iterator for joined W22 comparison after the common fill, P+0x322c.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-agenerr86-20261206T022708Z. Pipeline complete; local jobs ended; relay cleanup agenerr86-002 stops the Spark transfer worker if still present.
Next: restore saved production only; lower the joined consumed-capacity comparison while preserving W22 modulo-32 recurrence/liveness; use this B's one diagnostic capture only if needed, then generate/bsame/claim/load a changed B once and land on gain.
Blockers: none. No production landed; exact next measured site and retained refusal recorded.
