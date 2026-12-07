atetframe245: preserve complete metadata on reconstructed private reloads.

Candidate source: cb1e1a36ec42681a8bbf983a50ff8dc91809edec. Design basis: kprog/docs/design.md validation step 2 specializes the faithful ISA interpreter to P and compiles B before ordinary static checking. The candidate restores 9350e1a7d2 and its dependencies, then fixes metadata extraction on reconstructed root reloads and arithmetic.

Previous step read once: atetframe243/complete.json records generation failed at 9350e1a7d2. Its final llc-18 command refused MIR line 199805: expected a metadata node after debug-location. The non-greedy metadata search returned an empty operand. The repair retains complete numbered or inline locations and removes the original memory annotation from new arithmetic. Twenty-six focused reconstruction, private storage and provenance tests pass.

Retained live-set evidence from atetframe243: peak block 4263, 544 B / 68 cells before matching-join reconstruction, 472 B / 59 cells afterward; 40 B address-taken storage remains separate. These are static live-set measurements, not a final B frame. The candidate changes metadata only relative to 9350e1a7d2.

New B frame: 584 B. Instructions: 240901. New verdicts: ['refused']. State: saved-and-dropped. Error: none.
Retained e15887d196 remains refused at the processing limit, 16777217 processed, B231568 / P0x598. Every verdict remains with its B and generating commit. Verification source is recorded in candidate-comparisons.json. Generation alone has the 6 GiB limit; the Spark guest has 16 GiB. Retained and busy claims skip loads.

Named counts before -> after: Tetragon 0/1 -> 0/1. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain the coordinator census.
Exact next step: Restore cb1e1a36ec42681a8bbf983a50ff8dc91809edec in a new task worktree. Read frame-evidence.json and candidate-comparisons.json. If the final frame exceeds 512 B, use atetframe243/join-live.json (peak block 4263, 59 eight-byte cells) to shorten the next independent lifetime. If the indexed verdict reaches the processing limit, take one whole-run direct-observer capture for this B and record the three largest regions before changing the measured instruction. If generation failed, inspect the final command stderr in generation.log. Generate only post-BZEDvA while it lacks a retained acceptance; compare with the latest retained B and load only a new reservation.
Blockers: see final frame and indexed verdict
Raw output: /workspaces/kprog-raw/atetframe245. Generation PID 907750; completion PID 911015. Expected generation 2-10 minutes, Spark first verdict 5-15 minutes after transfer. Expected files: generate.rc, frame-evidence.json, candidate-comparisons.json, load-results.json, complete.json. Relay at the current pod address 10.42.1.20, port 20245.
