post-BZEDvA: share the observed stack-write coordinate with tag storage.

Predecessor bc1b0f5061 completed with a 592 B frame, 216497 instructions, 19 default objects and 52 spill objects. No claim or load occurred. The retained e15887d196 B has a 504 B frame, 19 default objects and 41 spill objects, and remains refused at 16777217 processed instructions, first refusal B231568/P0x598. The earlier full capture records 3205254 visits at P0x1978.

The net increase is eleven 8-byte objects. Object numbers are local and are not consecutive: the predecessor's prior description of IDs 60 through 70 was incomplete. Candidate-only IDs versus the baseline are 30,46,55,56,57,58,60,61,62,63,68,69,98,105,111,176,200; baseline-only IDs are 48,51,84,92,95,146. These set differences do not establish one-to-one semantic correspondence. measured-cause.json retains first-use instruction contexts. Slots 98 and 176 save alignment masks; slots 111 and 200 save a byte coordinate and its word index at generated source line 5232 (paired stack store).

Candidate 51f78492199390b59b9fc653a182f0e392c428da restores the saved clipped-release interpreter route and places the identity index observation before the byte/tag coordinate alias. The byte and tag stores share one observed coordinate instead of retaining pre-observation and post-observation values. Numerical indexes, value bytes, tag semantics and the observation remain. Design basis: kprog/docs/design.md step 2 specializes the faithful ISA interpreter to P, compiles B and submits it to the stock checker. All 61 focused tests pass; the release test exhausts clipped interval pairs, immediate counts and signed endpoint wrap.

State: complete. Frame: 592 B; 256779 instructions; {'count': 71, 'bytes': 592, 'kinds': {'default': 19, 'spill-slot': 52}}.
Comparison against retained e15887d196 B: different: btf rel .relkprobe/trusted sec kprobe/trusted.
Claim exits: [] (0 retained, 1 reserved, 3 busy).
Completion: {"accepted": false, "worktree": "drop", "landed_commit": null, "source_commit": "51f78492199390b59b9fc653a182f0e392c428da", "state": "complete"}.

Named application counts: Tetragon 0/1 -> 0/1; BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tracee 0/0 -> 0/0. Full application totals belong to the census. Each B retains its own verdict. Generation metadata records source and verification commits.

Background PIDs: {"driver": "748405", "pipeline": "750197"}. Raw outputs: /workspaces/kprog-raw/atetframe237. Expected generation: 2-10 minutes after launch; an eligible Spark guest result: 5-15 minutes after transfer. Generation alone has a 6 GB address-space limit. The guest uses 16 GiB. Current pod address: 10.42.1.20. The pipeline stops its transfer server on completion.

Exact next step: Restore saved candidate 51f78492199390b59b9fc653a182f0e392c428da in a fresh task worktree. Compare its captured ordered MIR with bc1b0f5061 using measured-cause.json and frame-evidence.json; reduce the remaining stack-store coordinate and alignment-mask lifetimes. Generate only post-BZEDvA, measure the frame, compare with bsame.py, and reserve and load only an eligible changed B once.
Blocker: generated frame exceeds 512 B.
