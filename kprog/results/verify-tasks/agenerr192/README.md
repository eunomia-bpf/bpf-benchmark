Tracee post-xKDiTz: exact byte materialization of native remaining capacity

Production candidate beccfc5588f0fe2fc940d3870c3aa157e8d7c82d; generation and verification source are this commit. Restore 281fa1f8f4 on current master, split the proven W22 value into independent low and high byte cells, reconstruct the exact word, and retain its established interval mask. Native reaching definitions and carry guards prove 0 <= W22 <= 16384. Flags, ordered byte accesses, native register values and both exits remain. Fourteen focused semantic and compilation tests pass. Design: I is a faithful 1:1 translation of native semantics without additional checks (kprog/docs/design.md:429).

Capture of 281fa1f8f4: total head visits 1244 / 1230 / 1202 / 1165, differences -14 / -28 / -37. Three heaviest heads: P0x3ec4/B43465 148 visits; P0x40fc/B45336 148; P0x3fe0/B44405 141. Each has eleven fp-352 forms (native W22), seven fp-64 pointer forms and three iterator-index forms. Within a single reference, the byte temporary has three forms and the iterator has two. Native-value-comparison.json retains every differing value next to the agenerr190 evidence. Predecessor server 1976941 and collector 1977149 have exited; no duplicate diagnostic was run.

Current status: generation-running. Rounded call chain: pending B. Pipeline: {}.
No new checker verdict recorded yet.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none generated or loaded.

NEXT: Pipeline completes the current generation, bsame comparison, frame accounting, index claim, one changed-B Spark load, verdict indexing, landing on a named gain or saving and dropping the candidate, then updates this receipt. Continue only the missing step from pipeline-state.json and retained logs; do not repeat generation, completed claims or loads.
Background PIDs: {"generate": "1987377", "loadserver": "1987378", "pipeline": "1988284"}. Expected output: /workspaces/kprog-raw/agenerr192/generate.done, static-frame.json, records.json, agenerr192-000-result.tar.gz, collection.done, instruction-evidence.json. Generation normally finishes within 15 minutes from launch, relay load within 5 minutes of dispatch. The task worktree is removed by the pipeline after its verdict; its TTL is three hours.
Blockers: background generation or first-load completion pending.
