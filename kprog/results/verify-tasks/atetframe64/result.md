Candidate be073653d8 committed; no production landing and no new verdict yet.
be073653d8 — Keep scalar comparison operands separate from pointer materialization.
Restored frame stack: db5b83443c, 8f176c4b9c, 5cbdf6624a, ac97b00515, 4b156e6333, 9499e6290a, fcb60e9d26.
Tetragon post-BZEDvA retained acceptance 0/1 -> 0/1; candidate pending. Frame group 0/16 -> 0/16; other applications zero generation/loads.
Retained B at 8630d60224: refused, 2775142 processed, B681589, P0xf0. Native W23 is defined by P0x4c ldur; the retained path copies a filter_map pointer into the shifted operand. Source facts and B instructions are in instruction-evidence.json.
Checks: 60 native NZCV boundary cases passed; branch/fallthrough/loop/initialization tests passed; three constant-join cases passed; seven frame-stage functions match saved source structurally.
Pending PIDs: generation 201608, finish driver 202133, HTTP 202132 port 19564. Expected finish ~2026-12-06 01:08 UTC. Outputs /workspaces/kprog-raw/atetframe64/{generate.rc,finish.rc,load-results.json,vlog.txt}; the driver compares B, claims, loads only reserved changed B once, and indexes the verdict.
Worktree /var/tmp/kprog-worktrees/kprog-atetframe64 remains active for the running generation; created ~00:48 UTC, TTL at most 3h.
Next: collect outputs and source identity; on a post-BZEDvA gain run wt.sh land atetframe64, then fourteen remaining requests without acceptance. Otherwise map the new refusal and wt.sh drop atetframe64. post-JJoagQ belongs to atetframe63. Stop HTTP PID 202132 after exact command-line verification once results are collected.
Blockers: candidate verdict pending; no infrastructure blocker observed. Verify commit c65d03ba6587a59916d4e33853e8757c12664b10.
