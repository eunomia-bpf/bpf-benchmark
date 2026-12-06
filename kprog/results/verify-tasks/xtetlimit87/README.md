# xtetlimit87: constant-address Boolean result stores

Candidate 8d62330da1fda5dbdbb4a2f0ee1362c89b9320d2 restores fc9fea6e64 on master 929a867d6f and specializes the native P0x1d30 result store. Its proof recognizes a closed 297-instruction lifetime with 293 source-state facts. RBX is exactly one of 0, 4, 8, 12; every relevant source context has RSP alias -280. The four result destinations are frame offsets -216, -212, -208, -204, each 32 bits. The earlier Boolean analysis proves the published EAX is 0 or 1. The emitter selects those constant addresses while preserving native bytes, full comparison operands, native registers, and flags. Native store metadata uses the existing stack-write operation.

Both representatives pass four premise-mutation rejection tests (three changed index sets and an unknown publication RSP alias), plus eight byte-equivalence cases covering the proved indices and Boolean values. store-proof.json and store-proof-second.json retain the facts. No equivalence between native frame aliases and checker spill offsets is presumed. The retained capture's fp-96/fp-104/fp-368/fp-400 combinations and instruction visits remain recorded at xtetlimit86; no new capture was run.

| Application | Accepted before | Accepted after | Refused before | Refused after |
| --- | --- | --- | --- | --- |
| Tetragon | 0/14 | 0/14 | 14/14 | 14/14 |

Representatives retain 0/2 accepted. Other application counts retain their earlier receipts. Candidate source is committed but unlanded; its generated B has no verdict at this receipt's timestamp.

The pipeline PID is 791358, started at 09:06:01Z on 2026-12-06. Generation runs on CPUs 8-19 with a 6 GiB per-process address-space limit and one worker. Guest loads run outside that limit. The pipeline generates both representatives, compares each to xtetlimit84 with bsame.py, checks the combined frame <=512 B, then uses vindex claim/add and loads only changed, reserved B once. Exit 0 retained and exit 3 busy skip loading. The expected completion window is 09:10-09:20Z; actual progress is in /workspaces/kprog-raw/xtetlimit87/{generation.exit,frames.json,load-results-all.json,load-driver.exit,end.utc}. Logs and objects remain in that persistent raw directory. This receipt records a running job, not a completed verification.

Next: inspect the pipeline exits and proof/frame evidence; summarize each available checker log with vlog.py. Record request-level comparison, claim and indexed verdicts. Land xtetlimit87 with wt.sh land only on named gains, then cover the remaining twelve requests. If neither representative gains, save/drop the candidate worktree and retain each new B verdict. On a generation or frame failure, correct the measured cause before any load. No retained B is recaptured or ordinarily reloaded. Remove only compiler intermediates after their step. The active worktree is /var/tmp/kprog-worktrees/kprog-xtetlimit87; it remains available to the running generator and must be landed or saved/dropped before its three-hour TTL.

Blockers: none recorded; generation is in progress. The session ends under the no-waiting rule while its pipeline continues. Timestamp: 2026-12-06T09:08:06Z
