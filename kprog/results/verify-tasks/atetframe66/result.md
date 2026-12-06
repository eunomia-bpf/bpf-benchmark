06450c92b6 — Track immediate sources in physical spill provenance (candidate, not landed; 10 additions/3 deletions including freeze row).
Predecessor be073653d8 generation exited 1 after 327.9 s: physical_spill_provenance line 5710 indexes an absent register match on an immediate spill store. Its driver exited before comparison/claim/load; old HTTP PID 202132 stopped after command-line verification.
Eight focused immediate/register-source checks passed; evidence and traceback are in kprog/results/verify-tasks/atetframe66/.
Tetragon post-BZEDvA retained acceptance 0/1 -> 0/1; frame group 0/16 -> 0/16; new candidate pending. Other applications: zero generation/loads.
B at 8630d60224 retains its refusal. No new comparison, claim or load has yet run.
Pending: generation PID 215784, collection driver PID 215785, HTTP PID 215783 port 19566. Expected generation finish ~2026-12-06 01:20 UTC, followed by relay/load. Raw /workspaces/kprog-raw/atetframe66/{generate.rc,finish.rc,load-results.json,vlog.txt}.
Worktree /var/tmp/kprog-worktrees/kprog-atetframe64 remains for running generation; created ~00:48 UTC, TTL deadline ~03:48 UTC.
Next: read generation/driver outputs; do not repeat a claim or load. On refusal map the first instruction to P then wt.sh drop atetframe64; on gain wt.sh land atetframe64, then the remaining frame requests without retained acceptance (post-JJoagQ belongs to atetframe63). Stop HTTP PID 215783 after checking its command line once collection completes.
Verify commit c65d03ba6587a59916d4e33853e8757c12664b10. Blocker: candidate generation/verdict pending; no infrastructure blocker observed.
