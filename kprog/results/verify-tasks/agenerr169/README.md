Tracee post-xKDiTz: generic byte-copy interval and native exit lowering

Read agenerr168 histogram.json and instruction-evidence.json once. The completed collection is at the agenerr168 root; its raw checker log is in diagnostic/. Three busiest iterator heads: B52521/P0x4700 (121 captured visits), B50554/P0x44c8 (121), B46620/P0x3fe0 (115). Their corresponding iterator-destroy sites have 338, 338 and 324 visits. They are generic fallback copies. Full snapshots, with numeric identities normalized, differ at live fp-8, fp-56, fp-72, fp-264, fp-312, fp-328, fp-360, fp-376 and fp-192. Backward BPF register/direct-spill liveness finds no differing live register at these heads. fp-360 carries the native next index (1 or 1..4095); the byte test R9 and iterator fp-232 are overwritten before their next use. loop-head-evidence.json keeps the individual observed intervals and the liveness method.

Production candidate commits (unlanded until the named request gains):
806668c173 Preserve the dominating arm64 address mask at base addition (restores 6fd8a9f7e9 prerequisites).
14c25742bd Materialize the arm64 generic-copy iterator index mask.
e26e213a21 Express the arm64 copy next index at its native bound exit.
79d181488c Compare generic arm64 copy lowering with native loop semantics.

The generic lowering materializes its existing masked iterator index and writes native next=bound at nonzero bound exhaustion. Splitting the existing zero-count comparison before the iterator keeps the initial next and byte when bound is zero. The native zero-byte exit, overlapping writes and NZCV are preserved. This follows design.md's faithful-interpreter requirement and uses the unchanged stock checker.

The map-path draft 58484580f3 was saved and dropped before any generated verdict because source-line evidence placed the measured head in the generic path. Its interrupted generation log is retained. A second generation was interrupted before a verdict to complete the native next-index exit change. Neither interrupted generation claimed or loaded B.

Validation: the generic native versus generated-fragment C comparison passes in ordinary and iterator modes for zero/nonzero bounds through 4095, zero-byte positions and overlapping copies, checking all native counter/next/byte results, memory and flags. The existing native map-copy comparison also passes, including its null-source cases. Only post-xKDiTz is generated.

Current counts: Tracee named 2/3; post-xKDiTz 0/1. No new checker verdict yet. Raw output: /workspaces/kprog-raw/agenerr169/. Source commit for generation: e26e213a21 (test commit changes no lowering).

Stage: generation running. Counts before -> after so far: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Zero new claims and loads so far.

Background Workspace PIDs: generation 1588852; transfer server 1589688 (http://10.42.1.20:42789/); collector/driver 1590325. Generation began at approximately 2026-12-07T13:30:28Z. Based on predecessor generation duration (815.7 s), generation and first-load collection are expected around 13:47Z. All guest loads run outside the generation memory limit, in a 16 GiB arm64 Spark guest. No Spark job has been dispatched yet.

NEXT: the detached resume.py reads generate.done, preserves candidate.c.gz, computes static-frame.json, compares against the most recent retained B with bsame.py's printed word, and claims only a different B. It skips retained/busy claims, leaves a >512-byte rounded chain unloaded, dispatches one claimed load through a new agenerr169-2 Spark relay request, collects and indexes its verdict, and lands only an acceptance. Otherwise it saves and drops the worktree. It writes completion-summary.json, result.md and the committed final receipt automatically. After resume PID exits, read pipeline-state.json, completion-summary.json, receipt-completion.log and result.md; if pipeline-error.txt exists, resume only its unfinished stage with existing claims intact. Do not regenerate or reload an already indexed B.

Task worktree: /var/tmp/kprog-worktrees/kprog-agenerr169. It is owned by the running driver until land/drop, with TTL under 3 hours. No other production path or request is changed.
Blocker: generation and its dependent first verdict are pending. The measured loop-head evidence is complete.
