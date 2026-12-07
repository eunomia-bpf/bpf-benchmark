Tracee runtime-destination scalar tag-range lowering

The agenerr136 pipeline completed with a same-B comparison against agenerr135. Its retained refusal remains B32029/P0x2e3c, 16,777,217 processed instructions, frame 392 B. No claim or load was repeated. The current-instruction-evidence.json and B-mapping.json.gz files named by the preceding receipt were absent; the first refusal was mapped using agenerr135 retained B-mapping.json.gz.

Candidate 70bc11267ac6f3bf32a7d470d88d87330f837184 restores prerequisites b95b859b39, d3b66d4f56, 50473b8667 and 2264282c05. The previous scalar range lowering required a compile-time destination and generated the same B. The new lowering enumerates constant logical tag slots for runtime in-bounds destinations and lengths. It preserves native byte writes, helper calls, all tags outside the range, and the original paths for copies and out-of-capacity ranges. Host checks passed 98,945 runtime destination/length pairs and 8,192 packed-tag executions over 512 capacities.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals come from the coordinator census. Generation and verification source: 70bc11267ac6f3bf32a7d470d88d87330f837184.

Detached generation/comparison/first-verdict pipeline is running.

Recorded 2026-12-07T02:54:00.336959+00:00. Workspace address 10.42.1.20. PIDs {"generate": "970813", "loadserver": "973763", "pipeline": "973764"}. Only generation has the 6 GiB limit; the guest has 16 GiB.
Expected outputs: /workspaces/kprog-raw/agenerr137/generate.done, records.json, static-frame.json, agenerr137-000-result.tar.gz, pipeline.done or pipeline.error. Remote directory /home/yunwei37/kprog-verify/agenerr137.
Pipeline deadline 2026-12-07T03:18:45.888320+00:00. Worktree expires three hours after creation.

NEXT: Read pipeline.done or pipeline.error and records.json once. The detached pipeline compares with bsame, claims, loads a changed B once, then lands on acceptance or saves and drops on refusal. If interrupted after upload, run driver.py --collect on the existing archive only. Do not repeat a claim or load. Inspect spark-relay/res/agenerr137-1.out for relay status.
Blockers: Generation or remote output pending; resume at the recorded output, without repeating completed steps.
