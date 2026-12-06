xtetlimit84: affine cursor candidate committed; generation/first-load pipeline running.

Unlanded production commits:
- f4574e23cce7f3875f792e8ba0993d5dd27901d4 Factor bounded cursor advances without narrowing native comparisons (1539 insertions,39 deletions).
- b1449f073e Account for direct native call entries in affine loop proof (6 insertions,2 deletions).

Restored six saved candidates in /var/tmp/kprog-worktrees/kprog-xtetlimit84. Full cursor=(entry+cumulative advance) mod2^32 at header/normal exit. Closed-CFG proof: ten countdown steps, cumulative advance<=400, so mask511 is identity. Original full comparisons and native address masks remain. Recognizer142 proof states; six rejected mutations;5280 modular steps;396 abstract recurrence states at ten iterations.

Retained landed counts: Tetragon accepted0/14 ->0/14, refused14/14 ->14/14; representatives retain2/2 refusals. Other applications unchanged. New verdicts pending; no gain or landing asserted.

Pipeline PID751750, raw /workspaces/kprog-raw/xtetlimit84, expected finish around2026-12-06T08:43Z. Generation alone under6GiB; guest loads outside. Script compares retained81 B, checks frames<=512, uses vindex claim/add, and loads each changed unindexed B once. gen.json records starting source f4574e23cc and any ending source b1449f073e; the latter adds the direct-call predecessor guard without changing matched emission.

Exact next step: inspect generation.exit/load-driver.exit/end.utc, gen/*/gen.json, frames.json, *-comparison.txt, *-claim.json, *-vlog.txt and load-results-all.json. Land with wt.sh land xtetlimit84 on a representative gain, then cover remaining twelve without acceptance. Otherwise wt.sh drop xtetlimit84 after preserving measured evidence. Keep worktree while pipeline needs it; TTL ends around11:17Z. Remove compiler scratch after the consuming step ends. Receipt kprog/results/verify-tasks/xtetlimit84/README.md. Only running generation/load work remains; no external blocker.
