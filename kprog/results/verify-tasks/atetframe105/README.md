Arm64 post-JJoagQ: pending

Tetragon named cohort: 0/1 accepted before; 0/1 after at landed source. BCC, Cilium, Katran, OTel and Tracee: zero named requests. The other fourteen requests remain conditional on a gained named verdict.

No production change landed.

Candidate commits:
03c2eab4edaabd1520184dd17b6b788063b6f37b Preserve proven arm64 frame offsets at native stack accesses
256df8d35cd87ec16ba44ad063528cb71620a26a Reuse disjoint arm64 spill bytes within aligned words
3496eefeda48c953e4a1c75446af93a5907311dc Shorten signed-bound and tail lifetimes in arm64 stack release
37b160101b98a4956df65eb35ac436c1b1abf424 Rematerialize known-zero paths of mixed arm64 spill components
c78f05c9425c9b05e23059e40ef6d1e0a561f685 Group ordered arm64 helper stack release for Tetragon

Source analysis at P0x13fc gives SP -144 or -128; its original -48-byte pre-indexed store gives SP -192 or -176 at P0x1400 in four call contexts. The generated identity expression carries this finite SP range before the original memory operation. Every analyzed context must have an exact integer frame offset; unknown and external aliases supply no narrowing. Original writeback, data stores and release effects remain in order. No additional branch or source acceptance predicate is emitted.

Design: kprog/docs/design.md specifies a faithful interpreter, 不插任何检查的纯翻译器. Twenty-eight focused tests passed.


Current verdict: pending.
Next step: Read pipeline-state.json and collect the one reserved first load; never regenerate or reclaim a completed B.

Background PIDs: {"generate": "527571", "pipeline": "528461", "finalizer": "530126"}. Generation was started near 05:18 UTC; expected generation and the subsequent Spark first load by about 05:30 UTC. Outputs: /workspaces/kprog-raw/atetframe105/pipeline-state.json, /workspaces/kprog-raw/atetframe105/load-results.json. Worktree remains at /var/tmp/kprog-worktrees/kprog-atetframe105 until the finalizer lands it or saves and drops it.
