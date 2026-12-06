Candidates committed in the task worktree, pending generation and verdict:
96f8dfb485 Restore compact arm64 provenance lowering on current source.
3278997d3f Carry ordinary array pointer facts through arm64 save and restore.
42 restored focused tests passed; 11 ordinary-array provenance tests passed.
Native cause: per-CPU-only map analysis omits ordinary filter_map array provenance. With ordinary-array tracking, P0x558 x19 is a nonnull 4096-byte value, origin P0x58, native offset 0..1023, kept through the callee save/restore. Existing use-site tag emission and architectural cells carry this fact. The generated frame cost is pending.
Landed counts: Tetragon post-BZEDvA 0/1 -> 0/1 pending; BCC/Cilium/Katran/OTel/Tracee zero named requests each. Conditional fifteen unchanged.
Background PIDs: {"generate": "678834", "candidate-generate": "683569", "pipeline": "683838", "finish": "684961"}. Expected generation/load completion around 2026-12-06 07:45 UTC.
Raw output: /workspaces/kprog-raw/atetframe131/. Generation status: generate.rc and candidate-generate.rc; frame evidence: frames.json; indexed verdict: load-results.json; pipeline-state.json and finish-state.json record progress.
The pipeline compares the candidate B with atetframe128/fixed-gen using bsame.py, stops on same or retained/busy claim, and loads a newly reserved B once in a 16 GiB Spark guest. The completion driver waits for both generations and the pipeline, then lands on an acceptance or saves/drops the worktree and commits the completed receipt.
Exact next step: read finish-state.json and the completed receipt. On a landed acceptance, run the conditional fifteen requests still without retained acceptance; otherwise use frames.json and the first-refusal evidence to split payload/tag lifetimes or rematerialize the source-proved address at use. Do not repeat an indexed load.
