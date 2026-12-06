atetframe214: constant SP writeback specialization, 2026-12-06.

Candidate 8fb88135bf10433bf3372d6a8c090cfa15ea91ef — Specialize constant positive SP writebacks with ordered byte releases.
Restored retained e15887d196 source in the authorized task worktree. Positive constant SP pre/post writebacks reuse the fixed-count ordered byte release. Unsigned SP addition, signed release condition, clipped byte operations, independent environment reads and subsequent tag resets are retained. Design: "compile-time specialization of trusted interpreter I to P" (kprog/docs/design.md).

Validation: eleven focused test files passed. Release equivalence covers constants 1/8/16/32/80/496, dynamic 16, zero, negative 16, clipped bounds and signed wrapping endpoints.
Named request post-BZEDvA: pending. Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0 (named cohort only).
Previous B at e15887d196 remains refused at 16,777,217 processed instructions, with direct frame 504 B.

Worktree: /var/tmp/kprog-worktrees/kprog-atetframe214 (active).
Raw outputs: /workspaces/kprog-raw/atetframe214.
Processes recorded: {"driver": "300833", "generate": "297871"}.
Expected finite pipeline finish: by approximately 20:40 UTC on 2026-12-06 (generation and return deadlines); failures remain in pipeline.error. Spark transfer uses the observed pod address 10.42.1.20, port 20214.
Expected generation: generate.rc, gen/*/trusted_arm64.bpf.o; expected Spark return: atetframe214-001-result.tar.gz; final pipeline output: complete.json, receipt-final.log.

Exact next step: Finite background driver follows generation with frame measurement, bsame against retained e15887d196 B, vindex claim/first Spark load/add, and an ordinary-log instruction histogram on refusal. It lands only a named acceptance, otherwise saves/drops the worktree, and commits the completed receipt. If pipeline.error exists, continue from pipeline-state.json without repeating an indexed load.
Blocker: post-BZEDvA has no accepted landed B yet.
