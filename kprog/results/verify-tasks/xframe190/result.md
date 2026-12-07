Production candidates, unlanded:
- 72acbbc891 Carry native stack interval and return coordinate lowering forward (inherited f3082c3f45/57f9e77e53).
- 8a09452554 Preserve native copy index interval inside numeric iteration.
Counts: Tetragon 0/33 -> 0/33; Tracee 0/19 -> 0/19.
Inherited B at 57f9e77e53: refused B31014, processed65763, frame480+0; exactly one indexed load, read without reload. Prior B at 548e2a8fd9: refused B101647, processed70240.
Measured cause: P0x13cb count AND4095; numeric iterator at B31008 loses count interval; B31010 offset reaches0xfffffff8; B31014 is native load P0x13f9. New lowering rematerializes the proven aligned count envelope (4088 here) before the existing native body, with flags kept. Sparse masks use the full envelope. Seven count tests and five related test files pass; native rendering confirms mask4088.
Running: pipeline PID1512620; generation PID1512621, 6GiB limit CPUs8-19. Expected finish near2026-12-07T12:34Z. Raw /workspaces/kprog-raw/xframe190/{generation.log,generation.exit,load.json,candidate-layout.json,bsame.log,verdicts/}. Driver compares xframe189 B, skips same/retained/busy and above512 chains, and loads a changed B once via claim/add.
Exact next step: after pipeline exit read generation.exit/load.json; summarize the new log via vlog.py. Acceptance: wt.sh land xframe190 then record landed hashes/counts. Refusal: preserve indexed verdict and record first refusal/P mapping/processed count before next lowering change. Complete only missing steps if the pipeline stops. Worktree /var/tmp/kprog-worktrees/kprog-xframe190 deadline2026-12-07T15:11Z; inherited xframe189 saved/dropped.
Blockers: candidate generation in progress; no other blocker. Receipt is kprog/results/verify-tasks/xframe190/README.md.
