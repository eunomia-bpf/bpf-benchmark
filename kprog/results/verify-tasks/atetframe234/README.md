post-BZEDvA: reduce fixed-release coordinate spill lifetimes.

Previous pipeline atetframe232 completed with candidate 18819515f2: frame 592 B, 184121 instructions; no claim or load. Its ordered MIR has 19 default objects and 52 spill slots. Retained e15887d196 has the same 19 default objects and 41 spill slots, frame 504 B. The net addition is eleven 8-byte spill objects (88 B); the candidate tail slots are IDs 60 through 70. measured-cause.json and candidate-additional-spill-uses.json retain their instruction uses. The retained B remains refused at 16,777,217 processed instructions, first refusal B231568/P0x598. The prior complete capture attributes 3,205,254 visits to P0x1978.

Candidate 21e1f66613a71d52bf2e74fe4e15a3cad4c22ced restores the predecessor interpreter route and places an identity register dependency on the old-SP base before each per-byte arena coordinate. Byte values, ascending independent input reads, wrapping behavior and clipped tag resets retain their semantics. Design basis: kprog/docs/design.md step 2 specializes the faithful ISA interpreter to P, compiles B and submits it to the stock checker. All 61 focused tests pass. The initial test invocation recorded one import-path error; the corrected invocation supplies kprog/arm64 on PYTHONPATH.

State: complete. Candidate frame: 592 B, 184424 instructions, {'count': 71, 'bytes': 592, 'kinds': {'default': 19, 'spill-slot': 52}}.
Canonical comparison against the last retained B at e15887d196: different: btf rel .relkprobe/trusted sec kprobe/trusted.
Indexed claim exits: none (0 retained, 1 reserved, 3 busy).
Completion: {"accepted": false, "worktree": "drop", "landed_commit": null, "source_commit": "21e1f66613a71d52bf2e74fe4e15a3cad4c22ced", "state": "complete"}.

Named cohort counts: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application totals belong to the coordinator census. Each B keeps its own verdict. Source and verification commits are recorded in the generation and comparison artifacts.

Background PIDs: {"driver": "695828", "pipeline": "696898"}. Raw outputs: /workspaces/kprog-raw/atetframe234. Expected generation 2-10 minutes after startup; guest result, when eligible, 5-15 minutes after transfer. The pipeline uses a 16 GiB guest, keeps the 6 GB limit on generation alone, and stops its transfer server on completion.

Exact next step: Restore saved candidate 21e1f66613a71d52bf2e74fe4e15a3cad4c22ced in a fresh task worktree. Use frame-delta.json, frame-evidence.json and its captured ordered MIR to identify the remaining spills and reduce the coordinate live ranges. Generate post-BZEDvA, measure its frame, compare with the retained B, and load only a changed eligible B under a new reservation. This candidate has no claim or load because its frame exceeds 512 B.
Blocker: generated frame exceeds 512 B.
