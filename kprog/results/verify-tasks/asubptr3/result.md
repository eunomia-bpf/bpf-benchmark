Completed the assigned frame-lowering step for all seven Tracee requests. Candidate d698c42316 includes a3244b4113 (13 production lines) plus fixed-entry derived-address rematerialization (56 production lines). Candidate is saved, with no production landing: Tracee accepted/refused remains 0/7 before and 0/7 after. The changed B has six first loads and one retained-index verdict; all seven bsame comparisons against the most recent retained request B report different.

The six return-request frames at retained e081171d41 use 576 bytes and candidate frames use 480 bytes. post-zxouP5 uses 592 bytes before and 512 bytes after. The intermediate first-request probe at a3244b4113 uses 568 bytes; rebuilding that exact MIR with the frame change uses 480 bytes and rematerializes eleven cells. check.log records seven targeted transformation checks.

Next step: start from post-5BycZy-evidence.json and post-zxouP5-evidence.json, programs.tsv, and the saved patches. Six return requests now first refuse at B10790, P 0x1fcc (ldrb w9,[x24,w8,uxtw]); the recorded state computes task_info_map + 200 for a one-byte read from a 200-byte map value. post-zxouP5 first refuses at B17101, P 0x1e90 (ldrb w9,[x23,w8,uxtw]). Establish the source copy bound and pointer provenance for these instructions before making a further lowering change. Preserve any genuine semantic refusal. Compare future B with the retained candidate and use the shared claim protocol before any first load.

Generation and load workers have completed. No background generation or loads remain. Raw objects, context associations, bytecode comparisons, claims and first-load logs are retained under /workspaces/kprog-raw/asubptr3/. The exact source and verify-tool commit is d698c4231626bb3bf910737122e221344b908b7b; programs.tsv contains the full recorded identity. HTTP transfer server PID 511458 is stopped at closeout.

Saved candidate patches:
- /workspaces/kprog-raw/worktrees-saved/kprog-asubptr3-20261205T063139Z/0001-Preserve-materialized-arm64-values-in-zero-tests.patch
- /workspaces/kprog-raw/worktrees-saved/kprog-asubptr3-20261205T063139Z/0002-Rematerialize-private-frame-addresses-from-fixed-ent.patch
