Candidate c52bd2a375 Preserve proved arm64 context tags through scalar spills: saved, unlanded.
Completed predecessor pipeline: post-BZEDvA refused at B1348 after 5,122 processed instructions; exactly one indexed load. This task: zero generation, claim or load.
B1348 maps to native P0x18c ADD x8,x20,x8,lsl #3. Native must facts: x20 nonnull process_call_heap value, x8 0..4. The checker follows stack tag 4 after an unrestricted u32 tag reload and combines an unbounded scalar with the map value.
Tetragon named scope: 0/1 -> 0/1 on landed source. BCC/Cilium/Katran/OTel/Tracee: zero named requests each. Other fifteen retain their verdicts.
No production change landed. Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe110-20261206T055449Z. Worktree removed.
Next step: Restore saved candidate c52bd2a375 in a fresh task worktree. Preserve the source-proved process_call_heap value provenance of x20 and x8 interval 0..4 at native P0x18c in the existing arithmetic lowering; generate post-BZEDvA, compare its B with the retained object using bsame.py, then claim and load only a different B once.
Shared instruction evidence with atetframe111 in atetframe112-handoff.md; its separate candidate verdict remains recorded.
No running background jobs; no external blockers. Receipt: kprog/results/verify-tasks/atetframe112/README.md.
