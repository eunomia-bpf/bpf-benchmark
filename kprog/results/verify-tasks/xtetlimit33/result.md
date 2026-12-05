Production: no landed change. Saved candidates:
808dd6e91e Open counted-loop specialization paths.
508187000c Restore scalar U32 stack tag candidate.
aeccad7b35 Restore scalar zero-flag candidate.
56818c84ee Restore pointer-width comparison candidate.
17b769cc3b Restore address-comparison materialization candidate.
5d05bacbc0 Lower decrement-borrow loops with numeric induction (89 added production lines).
827d340a22 Recognize prepared map lookup calls (2 added, 1 removed production lines).
Tetragon named cohort: 0/14 -> 0/14 accepted; 14/14 remain refused. Other applications outside scope.
Completed: two loops select through the production parser and render; nine exclusion checks; 100035 native SUB/SETB states; syntax compilation. The first generated B was bsame same and was not loaded. The changed B at 827d340a22 was bsame different, reserved, loaded once, refused and indexed.
Verdict: B27326/P0x167b invalid write to stack R10 off=-520 size=4; 6191 processed instructions. Main frame 520 B, helper 0 B. P0x1822/P0x19b4 numeric iteration keeps the original body, memory effects, exits and flags.
Saved: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit33-20261205T223416Z. Worktree removed; scratch removed; no background jobs.
Exact next step: restore 827d340a22 and prerequisites, inspect the spill feeding B27326/P0x167b, reduce the main frame by at least 8 B with source semantics intact, generate a changed B, compare against xtetlimit33/iter/gen, claim/load once, and land on a named gain.
Blocker: measured main-frame stack write at -520 exceeds the standard 512 B bound. No acceptance gain to land.
