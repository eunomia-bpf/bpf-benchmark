# post-JJoagQ predecessor verdicts and pending state capture

Scope: arm64 Tetragon post-JJoagQ, generic_retkprobe_filter_arg. Named-request acceptance before: 0/1; after: 0/1. No other requests were generated or loaded.

| Candidate source | Existing indexed verdict | Processed instructions | First endpoint | B instructions | Direct frame |
| --- | --- | ---: | --- | ---: | ---: |
| 4fdf9fc498 (UXTW; test follow-up 0f60101b6f) | refused | 23,362 | B56994, nearest generated P0x150c | 62,671 | 368 B |
| 8a2ee35673 (indexed displacement spill) | refused, processing limit | 16,777,217 | B17576/P0x1918 | 63,452 | 368 B |

Both candidates compared different from their retained predecessors; their original claim exits were 1 (reserved). These existing indexed verdicts were read without another claim or load. The UXTW endpoint reports an unbounded minimum during map-value pointer arithmetic. The 8a2ee35673 log reports stack 352 B. Both candidate direct frames round to 384 B. Their source and verification commits, B paths, log paths and instruction mapping are in predecessor-verdicts.json. Neither candidate was landed.

The 8a2ee35673 B had no state capture. capture-request.sh submits its one diagnostic capture on Spark1 with a 16 GiB guest and log level 6. The diagnostic preserves the indexed verdict. The input B and verification files are those retained under /home/yunwei37/kprog-verify/atetframe350/ws; no B regeneration is part of this capture. The transfer server uses pod address 10.42.1.20 and port 57352. Scripts pass syntax compilation.

The relay request has not returned an acknowledgment at receipt preparation. background-plan.json records the running workspace server PID, relay paths, expected archive, expected finish interval and exact next step. No further production change was made before the capture evidence exists. analyze.py produces the three heaviest backward-jump targets, their native mappings and printed differing register/stack values from that capture.

The predecessor worktree was saved and dropped within its TTL at 17:09:13Z. Saved candidate patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe350-20261207T170913Z/. Candidate 8a2ee35673 remains in the shared object store. Raw records: /workspaces/kprog-raw/atetframe348/, /workspaces/kprog-raw/atetframe350/, /workspaces/kprog-raw/atetframe352/.

Next: collect the diagnostic without another capture, run analyze.py, implement the lowering change for its measured heaviest-head value, then generate post-JJoagQ, compare executable B, and load a changed B once using the shared verdict claim protocol. Record frames above the 512 B combined limit without loading. Land only if the named request gains.
