aframe327: frame measurement collected; reserved first load queued.

Candidate commit: 0bbfe45d2a39f12d7a4c23d680537e21e5a9bac4, Narrow arm64 packed tag words while retaining native values (production and focused fixtures, unlanded in aframe326). This session made no production change and created no worktree.

Counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications are outside this task's scope.

The completed aframe326 generation reports a 456 B frame, no helper frames and a 480 B rounded chain. The aframe324 candidate measured 528 B / 544 B rounded chain. bsame.py reports different executable section and relocations. aframe326 reserved the first load at 2026-12-07T19:20:08Z, key fbd7ffbc905ec1879425a965b85d2e4b6f5742dccbadd025e70d77b979b8c737. This session made no claim and ran no load. At 2026-12-07T19:21:19Z the relay request remained queued, relay output and result archive were absent. The reserved load has no new verdict yet.

Retained verdict: ba172398b5 B refused at B98937 / P+0x1430 after 9,229 processed instructions, R2 scalar where a pointer is expected. The aframe324 over-limit B stays unloaded. Candidate 0bbfe45d2a has its own pending first verdict.

Background: aframe326 driver PID 1918615 has exited. Transfer server PID 1931019 is running at 10.42.1.20:41926; the observed pod address matches the relay request. Queued request: /workspaces/.agent-state/kprog-lanes/coordinator/spark-relay/req/aframe326-001.sh. The relay starts a detached Spark1 worker in /home/yunwei37/kprog-verify/aframe326-000; its PID will be in spark-relay/res/aframe326-001.out. Result upload: /workspaces/kprog-raw/aframe326/aframe326-000-result.tar.gz. Worker log: /home/yunwei37/kprog-verify/aframe326-000/worker.log. The relay normally dispatches within about 30 seconds; guest completion time is not yet recorded.

Exact next step: once the archive exists, run python3 /workspaces/kprog-raw/aframe326/collect.py < /dev/null once, recording the verdict through its existing vindex add and vlog.py calls; do not claim or load again. On acceptance, add current freeze-open.tsv evidence rows and land aframe326 with wt.sh land aframe326. On refusal, record the first instruction, processed count and native P mapping next to the retained refusal, then continue the named lowering change in a fresh aframe327 successor worktree. Before 21:58 UTC, land the aframe326 worktree on a named gain, or preserve/drop it with wt.sh drop aframe326; its candidate remains recoverable by hash. No session waits for the queued load.

Evidence: /workspaces/kprog-raw/aframe327/pipeline-snapshot.json; /workspaces/kprog-raw/aframe326/completion.json, generated-checks.json, comparison.txt and claim.json.
