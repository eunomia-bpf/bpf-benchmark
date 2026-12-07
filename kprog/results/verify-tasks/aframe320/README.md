aframe320: generation and detached follow-through running; no new checker verdict yet.

Production candidates (task worktree only):
- 7eb544bcad Reuse invocation-local arm64 probe scratch across sequential loads.
- 2e5443b44e Preserve concurrent lowering changes with the scratch candidate.

Previous result read once: fa0f4c7f92 has frames 944/48 B (rounded chain 1024 B), compared different and remained unloaded. No prior claim or load repeated. Retained ba172398b5 refusal is B98937 / P+0x1430, processed 9229, frames 480/16 B. Frame evidence identifies 35 separately allocated eight-byte probe objects, a 128-byte capture.compact object, and increased spills.

The candidate reuses invocation-local probe scratch after each result becomes an independent value. Fixture: all 48 sequential width/tag results retained. Packed arithmetic: 4096 combinations passed. Helper provenance: four cases passed. Concurrent master lowering changes retained by three-way merge against prerequisite base dcc88d422231.

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications retain their receipts.

Live jobs: generation wrapper PID 1795565, gen.py PID 1795566; detached follow-through PID 1799052. Worktree /var/tmp/kprog-worktrees/kprog-aframe320, candidate 2e5443b44e. Raw outputs: /workspaces/kprog-raw/aframe320/. Expected finish within 15 minutes of this receipt. Driver records frame comparison and bsame result; above-limit B remains unloaded. Otherwise vindex reserves at most one changed-B load; accepted candidate lands, other completed results are saved and dropped. Driver commits the final receipt.

Exact next step: read completion.json and followthrough.done once they exist. If complete, read generated-checks.json, frame-object-comparison.json and comparison.txt, plus vlog.txt/refusal-mapping.json only when a new load exists. Follow final result.md. If incomplete, inspect driver.log/followthrough-error.txt and finish only the missing step without repeating a claim or load. Keep a live worktree only while its running job needs it; land or drop before its 3-hour TTL.
