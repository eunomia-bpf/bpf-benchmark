Tracee constant scalar stack-tag range specialization

Retained baseline B at e1b2dbe61b remains refused: B30850/P0x4dfc, 16,777,217 processed instructions, frame 392 B. No baseline load was repeated.

The diagnostic retained 895,578 instruction records. Largest exclusive natural-loop regions: B27150/P0x2d74 48,618 visits; B32862/P0x3540 39,221; B19608/P0x2d44 13,556. These are retained capture counts. Leading-loop R2 has precise offsets 0,8,16,24,32,40,48,56; R5 has observed values 0 and 8. Live direct stack words with differing observed values: fp-32, fp-72, fp-80, fp-128, fp-136, fp-144, fp-152, fp-160, fp-176, fp-200, fp-248, fp-256, fp-280. The observed R10 frame base, map-value pointers and saved frame pointers have invariant offsets. instruction-evidence.json records exact scalar intervals, tag values, direct-stack liveness and the limits of reconstructed delta state.

Candidate 50473b8667c70ff26474a2edaeba1c9c24bba60e specializes compile-time non-copy in-bounds scalar tag ranges to fixed logical tag writes. Native bytes, helper calls, return values and tags outside the range keep their semantics. The leading loop has destination index 80 and length 64, covering tag slots 10..17. Variable ranges and copy ranges retain their existing lowering. Local checks passed 2,048 constant ranges and 8,192 tag-layout executions over 512 capacities. Prerequisites restored as b95b859b39 (746c182063) and d3b66d4f56 (e1b2dbe61b).

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals belong to the coordinator census.

Generation/comparison/first-verdict pipeline pending.
Generation and verification source: 50473b8667c70ff26474a2edaeba1c9c24bba60e. No production change landed yet.
Workspace address: 10.42.1.20. Local PIDs: {"generate": "950529", "loadserver": "950530", "pipeline": "951462"}. Expected files: /workspaces/kprog-raw/agenerr135/generate.done, records.json, static-frame.json, agenerr135-000-result.tar.gz, pipeline.done or pipeline.error. Spark directory: /home/yunwei37/kprog-verify/agenerr135. The guest is 16 GiB; only generation has the 6 GiB limit.

NEXT: Read pipeline.done or pipeline.error, records.json and spark-relay/res/agenerr135-1.out. Collect an existing returned archive with driver.py --collect only; do not repeat a claim or load. Continue the already-started generation or first load. The task worktree expires about 2026-12-07T05:27Z.
Blockers: generation or remote output pending; continue from the recorded outputs without repeating a retained verdict.
