Production commits (unlanded):
76ee6d07adb3116967113e41c2b11bae3619752a Preserve release predicate dependencies during arm64 frame lowering
8c461ae426d974d13188525dd2678249bc9857dd Retain code and outer-return tag spill dependencies
cab9dfd2c241a95d2b35e35a84dd4a169f07b313 Preserve predicates selecting saved-return tag fallbacks
982e378f86ca6250fc1855a72fd529b6012221dd Integrate dependency-preserving arm64 spill component storage
f32c7fb240d31f08e8945aaa83dc2740fbf52c75 Reconstruct initialized constant spills at their reads
28beab525d13e733c18fd8538ca11e0756febd97 Preserve zero-cell forwarding in integrated arm64 frame lowering
957c69a97295e2f131fdbab5a82f2f1729453b31 Separate direct simulator register cells by reaching definition
1b5f52a4ea7d8dec0cc84cf7cd6b1133d39abd96 Retain default-cell declarations in component storage lowering
Restored and integrated the frame stages; focused unit inputs passed.
Diagnostic physical frames: post-JJoagQ 584 -> 568 bytes; post-BZEDvA 584 -> 568 bytes.
Retained Tetragon counts: representatives 0/2 -> 0/2; frame cohort 0/16 -> 0/16. Other applications unchanged.
No new verdict is claimed while generation runs.
Background PIDs: 102884 (Generate both representatives from the committed task source), 112397 (Compare B, claim once, package, dispatch Spark and index returned verdicts), 103696 (Transfer the claimed inputs and receive Spark output).
Expected generation finish: 23:49Z; automatic comparison/load/collection: 23:51Z.
Exact next step: read /workspaces/kprog-raw/atetframe58/finish.rc and load-results.json; use the indexed verdicts once, map each first refusal to the new B and source instruction, and land if a representative gains; otherwise save/drop the candidate and record the remaining frame component. On finish.rc=1 inspect finish.log and per-stage logs and existing claims before resuming. The Spark request and PID will be in spark-relay/res/atetframe58-001.* once dispatched.
Blocker: generation and first-verdict collection are still running; no representative acceptance is recorded for the candidate.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe58; created 23:23Z, TTL deadline 02:23Z. Keep it while generation reads its committed source, then land or save/drop it.
Receipt: kprog/results/verify-tasks/atetframe58/README.md.
