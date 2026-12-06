Native tail candidate first-verdict collection recovery

Named request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.
Production candidate: 90fc14e2e0ac6807aa81e9ca31ae69298ff1480d (unlanded). No production change landed in this task.
Counts before -> landed after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications are outside this task.

Status: collection repair dispatched; original claim reserved.
Relay agenerr124-1 identified a packaging PermissionError after the guest run completed. Recovery agenerr124-4 validates the retained input identity and completion marker, packages only existing output files, and uploads that archive. The bounded local collector validates and indexes this original verdict, summarizes its counters, commits the receipt, and then stops the original transfer server.

The retained 5a67c1f398 bytecode remains refused at 16,777,217 processed instructions. Candidate bytecode SHA256: 033f87e729e7da24979330e74b7279fa05f23d3814a3baaa35d719c0d6af417f; frame 368 B, rounded frame 384 B. Prior bsame result: different. Original claim key 44aab9639e57fe71a71f3f88174badd890f7fd236d78cb8241be89f1680ea82e belongs to agenerr123. Read-only lookup at 2026-12-06T23:16Z returned no retained verdict. This task issued zero new claims and zero loads.

Relay requests agenerr124-1 and agenerr124-2 inspect the original worker PID 2060182 and guest output. Request agenerr124-3 transfers only an already existing result archive; it starts no load. Response paths: coordinator/spark-relay/res/agenerr124-1.out, -2.out and -3.out, with matching .rc files. Request agenerr124-1 returned a completed worker with PermissionError while copying counters.json into the root-owned guest results directory. Request agenerr124-4 repackages the already existing verdict and counters with appropriate file permissions and transfers the archive. It starts no guest and performs no load.

Raw recovery output: /workspaces/kprog-raw/agenerr124/. Original artifacts: /workspaces/kprog-raw/agenerr123/. Transfer server PID 540871 serves port 45593 at 10.42.1.20; retain it until collection succeeds. Original finite collector PID 547306 exited at its 20-minute deadline. The recovery collector PID is in /workspaces/kprog-raw/agenerr124/recovery.pid; it runs for at most 12 minutes after launch and writes recovery.done or recovery-timeout. It never starts another load.

Exact next step: read recovery.done, recovery.log and the relay responses. If collection succeeded, use instruction-evidence.json and the indexed verdict. On acceptance restore candidate 90fc14e2e0 and checks cdaf63d77a onto current master in a managed task worktree, open the named frozen paths with evidence, and land when the named requests gain. On refusal change the measured leading source group, preserve source semantics and the 512 B bound, generate only this still-refused request, compare bytecode, and load a changed bytecode once under the index protocol. If no archive arrived, inspect the relay responses and original remote run.log, recover only the missing collection, and preserve the original claim. No duplicate load is authorized by an absent upload.
