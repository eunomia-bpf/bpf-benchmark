Arm64 Tetragon post-JJoagQ paired register dependency verdict, 2026-12-06

Candidate 0641e38aac437e541c673a2c083c453ba7611c2c, Preserve physical register alias dependencies in spill analysis, on restored chain 6808fa7a3d, produced a different B from atetframe111 according to atetframe115/comparison.txt. Its single first stock-checker load in atetframe115 is indexed as refused: B1247, 6,134 processed instructions, 440-byte stack. Verification source: c65d03ba6587a59916d4e33853e8757c12664b10. Read-only lookup returns the existing indexed refusal, key 8d6e748277a2c5975d38b748feb8eeb3ac65dfa7bcf3c927e644e723cec9e21a, recorded 2026-12-06T06:11:25.906872+00:00. This task made no claim, generation or load. The earlier B at 9da16c8dff retains its refusal at B44819/P0x14bc after 4,929 processed instructions.

The first refusal maps to P0x138, ldr w10, [x10, x29]. Re-rendering the retained native proof with exact candidate source matched every one of the four BTF line records in the bounded source window. Eleven observed accesses to stack slot -304 also matched their recorded source statements. The retained native proof is byte-identical to atetframe111. These checks render source for mapping only; they generate no new B.

At B1243 the native index is shifted left by two and has interval 0..16. B1244 reloads stack slot -304, B1245 adds the index, and B1247 loads a 32-bit value at displacement 24224. On the first recorded visit, slot -304 holds a process_call_heap map pointer. On the refusing visit, B1244 reads zero, so B1245 leaves a scalar interval 0..16 and B1247 receives a scalar base. Both visits remain in checker-instruction-context.json.

The slot's save/restore evidence identifies the next compiler step: B31544/B31545 at P0x1404 (stp x20, x19, [sp, #32]) reads the process_call_heap pointer and subsequently uses slot -304 for a pointer into .bss.kprog_stack. B33783 and B33811 map to P0x14b0 (ldp x20, x19, [sp, #32]); B33811 writes zero to slot -304 before the refusing revisit to P0x138. The bounded restore checker context and native callee instructions are retained. This is an observed typing failure; the source of that zero still needs tracing through native stack storage and its value/tag representation.

The predecessor finalizer completed, recorded the refusal, saved its candidate to /workspaces/kprog-raw/worktrees-saved/kprog-atetframe115-20261206T061128Z, and removed its worktree. Candidate ancestry is absent from local HEAD, origin/master and the queried remote master 671a320774f61ba833c00b7f57b4471bec89df22. No production change landed in this task. The other fourteen frame-group requests were conditional on a landed gain and keep their existing verdicts.

| Application / named scope | Accepted before | Accepted after on landed source |
| --- | --- | --- |
| Tetragon, post-JJoagQ | 0/1 | 0/1 |
| BCC | 0/0 named | 0/0 named |
| Cilium | 0/0 named | 0/0 named |
| Katran | 0/0 named | 0/0 named |
| OTel | 0/0 named | 0/0 named |
| Tracee | 0/0 named | 0/0 named |

Analysis used an authorized atetframe117 worktree with the exact saved candidate dependencies restored; its restored source was saved and dropped after analysis. No task worktree or background process remains. Raw evidence: /workspaces/kprog-raw/atetframe117/. The local atetframe116 handoff is coordinator/cx/atetframe116/atetframe117-handoff.md. Its post-BZEDvA refusal maps separately to P0x558 after its own x20/x19 save/restore; addresses are request-specific.

Exact next step: restore the saved 6808fa7a3d + 0641e38aac candidate chain through wt.sh in a fresh task worktree. Trace the x20 pointer's full-width native save at P0x1404, its value/tag storage, and restore at P0x14b0, focusing on B33811's zero write and B1244's later zero read. Establish whether native semantics preserve the map pointer across that path before changing lowering; preserve genuine semantic refusals. For a justified faithful lowering fix, regenerate post-JJoagQ, compare against the retained 0641e38aac B with bsame.py, and load only a changed unindexed B once. A named gain permits landing, checking origin/master, then expanding to the remaining fourteen requests. Share the save/restore findings with the post-BZEDvA task.

Blockers: none for this verdict-recording step. The measured static typing refusal is the next compiler issue.
