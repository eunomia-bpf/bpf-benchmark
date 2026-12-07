Recover existing candidate result packaging for post-xKDiTz

Candidate: c240dd01bda73ce93f8fc2fde1678d30228bfc74, still unlanded. Request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz. Verification source: c240dd01bda73ce93f8fc2fde1678d30228bfc74.
Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain with the coordinator census.

Read agenerr131-2 and agenerr131-3 once. The result archive was absent. The candidate driver exited with PermissionError while writing the diagnostic counters.json into the guest-owned verdict directory. In load.py this copy follows the successful guest-status assertion and per-request JSON-count assertion. The candidate verdict remains to be read; no verdict is inferred from these assertions. Existing B at 8223ea2e2d retains its refusal at B32955, P0x3540, processed 16,777,217, frame 376 B.

Published atomically: spark-relay/req/agenerr132-1.sh inspects the retained guest log and per-request result files; agenerr132-2.sh checks the original input-member hashes and guest completion, packages the existing result files with a fresh identity manifest, and uploads the archive. Neither request generates, claims, or loads B. The recovery does not rewrite the guest-owned files. Workspace address was read with hostname -I: 10.42.1.20. Existing transfer server PID 802847 was present at port 37489. No task-local background job was started.

Status: recovery requests queued; no relay responses yet. Remote load driver PID 2082626 had exited as reported by agenerr131-3. Archive expected at /workspaces/kprog-raw/agenerr130/agenerr130-000-result.tar.gz; completion expected at the next relay pickup plus archive upload, actual relay availability unknown.

NEXT: read agenerr132-1 and agenerr132-2 responses. When the existing archive is present, run python3 /workspaces/kprog-raw/agenerr130/driver.py --collect < /dev/null, then summarize its per-request log with coordinator/tools/vlog.py. Do not repeat claim or load. On acceptance, add current freeze-open evidence and land agenerr130 with wt.sh land, then record the census line. On refusal, map its first refusing instruction to P and use agenerr131/loop-evidence.json incoming states for the next semantics-preserving change in a fresh agenerr132 worktree; compare regenerated B with bsame.py before any new claim/load. Predecessor worktree was created about 00:55Z, TTL ends about 03:55Z; save/drop it before then if it cannot land.

Blocker: candidate verdict files remain on Spark pending relay recovery. No production change or task worktree was created in this session. The measured compiler cause and existing verdicts remain as recorded by agenerr130/131.
