Slot-26 saved-link tag storage and first verdict

Candidate production: 8223ea2e2d. Restored prerequisites: 1d7e292ef8 (90fc14e2e0), 41ee7c35a7 (cdaf63d77a). Evidence: d3e5ab834e.
Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Host checks: 512 capacities, 1024 reset cases, 8192 executions passed.
Worktree action: drop; log: /workspaces/kprog-raw/agenerr126/worktree-drop.log.
Verdict details: [{"request": "arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz", "status": "refused", "source_commit": "8223ea2e2ddcc20b39c2e8b45f7303258dae3da3", "verify_commit": "8223ea2e2ddcc20b39c2e8b45f7303258dae3da3", "log": "/workspaces/kprog-raw/agenerr126/results/agenerr126-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz", "mode": "one-changed-B-load", "claim_rc": 1, "first_instruction": "B32955", "processed": 16777217, "source_mapping": {"B": 32955, "file": "/var/tmp/kprog-worktrees/kprog-agenerr126/kprog/arm64/../verifier_range_shaping.h", "text": "    ARM64_SIM_L_TAG_SET(index, tag);", "line": 230, "section": "kprobe/trusted"}}].
Next step: Read verdict-summary.json and the first refusal in vlog.txt; continue from the saved candidate and mapped instruction in B-mapping.json.gz. Retained and busy index results require no additional load.
No automatic further generation or loads.
