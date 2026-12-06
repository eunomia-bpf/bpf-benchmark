Slot-26 saved-link tag candidate and first-verdict handoff

Request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz (Tracee).
Counts before -> current: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Candidate verdict pending.
Production candidate: 8223ea2e2d, independent slot-26 tag storage with matching lifetime-reset grouping. Prerequisites restored as 1d7e292ef8 (90fc14e2e0) and 41ee7c35a7 (cdaf63d77a). Evidence commit: d3e5ab834e.
Host checks passed: 512 capacities, 1024 reset cases, 8192 executions. Native access analysis finds one save at 0x8 and one restore at 0x5040 for slot26; 58 prior neighbor-reset masks have no overlap with its tag bits. The retained refusal at B2352/native 0x5048 has 321777 processed instructions and a 0..10 return-tag interval. The return contract stays unchanged.

Generation is running. The detached post-generation driver checks the frame limit, compares with bsame.py, observes the shared verdict claim protocol, and schedules one changed-B load on Spark1 in a 16 GiB guest. The driver stops on retained and busy claim results. It collects and indexes any first verdict. The completion driver lands on acceptance, otherwise saves and drops the worktree, then commits the final receipt and updates result.md.
Background PIDs: {"generate": 644419, "server": 644420, "postgen": 649283, "finishwatch": 651311}.
Expected completion: generation plus first load; detached driver deadline about 2026-12-07T00:10Z. Task worktree was created near 2026-12-06T23:33Z; it must be landed or saved and dropped before 2026-12-07T02:33Z.
Worktree: /var/tmp/kprog-worktrees/kprog-agenerr126.
Outputs: /workspaces/kprog-raw/agenerr126/generate.done, postgen.done or postgen.error, records.json, static-frame.json, verdict-summary.json, vlog.txt, finalize.done or finalize.error, completion-commit.log. Relay: spark-relay/req/agenerr126-1.sh and matching res files once generation completes.

Exact next step: read finalize.done and the final receipt if present. If generation or collection stopped, inspect postgen.error and generate.log; continue from the named output and claim without repeating any completed load. If finalization stopped, inspect finalize.error and worktree-land.log or worktree-drop.log, then finish the recorded action and commit its receipt. No further source change is needed before this candidate has its verdict.
Blockers: none observed; generation and first-verdict collection remain in progress. No timing runs.
