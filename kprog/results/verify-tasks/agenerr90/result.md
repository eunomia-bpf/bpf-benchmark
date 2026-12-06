Candidate 28409f085e — Lower bounded arm64 fills as full words and exact byte tails (committed, generation pending; source not landed).
Tracee named cohort 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1; candidate verdict pending.
Measured cause: retained diagnostic's B18914–B18917 at P+0x3220 memset occurs 795 times; 610873 captured records across 9668 instructions.
Actual old/new helper passes 131072 sanitizer comparisons across all 4096 masked lengths and eight alignments.
Retained B at 2d172060ec remains refused at processed 16777217, B23631, frame 288 B. No second capture or ordinary load of that B.
Running local PIDs: generate=384985, server=386037, complete=386038, finalize=388193.
Spark1 launch: relay agenerr90-2 (agenerr90-1 ended before loading because the transfer port differed; corrected to recorded dynamic port 36869).
Expected outputs: /workspaces/kprog-raw/agenerr90/generate.done, records.json, agenerr90-000-result.tar.gz, finalize.done; expected within 5–10 minutes. Generation process only has the 6 GB limit.
Next: the detached complete.sh compares with bsame.py and stops on same or retained/busy index status, packages only a reserved changed B, and collects its one Spark verdict. finalize.sh then runs finish.py: land on acceptance, otherwise save/drop the candidate, commit final receipts, and update this result.md. If finalize.error exists, inspect it and continue from records.json without repeating a claimed/retained load.
Blocker: generation and its first-verdict pipeline are pending. Candidate worktree /var/tmp/kprog-worktrees/kprog-agenerr90 is owned by that pipeline; its finalizer removes it.
