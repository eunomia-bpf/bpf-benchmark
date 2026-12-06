Arm64 Tetragon post-BZEDvA operand-interval verdict, 2026-12-06

Candidate 7f38dc1d028714d67d62759f6714d697976259dd (Preserve proved arm64 arithmetic operand intervals), on e6c24e47de (Preserve proved arm64 context tags through scalar spills), generated a different B from atetframe110 according to the retained bsame comparison. Its single first load in atetframe114 is indexed as refused: B167622, 10,015 processed, 472-byte stack. The verification source is c65d03ba6587a59916d4e33853e8757c12664b10. Read-only index lookup in this task returns that existing refusal, key 7eab6fee4ff7f3b355167b0ed14852d806eabe6238e2e7a564d0dceddc67c29b, recorded 2026-12-06T06:07:24.828310+00:00. This task generated and loaded zero B.

The first refusal maps to P0x558, ldr w8, [x19, #4], in filter_file_buf. B167622 is the address addition R1 += R2; the retained checker classified both operands as pointers. Re-rendering the retained native proof with unchanged candidate source matched all 27 BTF line records in the bounded source window, including exact line 4644 for this load. The source must facts at P0x558 have no x19 fact. The native proof object is byte-identical to atetframe110 (native-proof-identity.json). The earlier B at P0x18c retains its separately recorded refusal; this candidate reaches the later native load.

The immediate predecessor call is P0x554 to filter_char_buf_prefix at P0x144c. This native callee saves x20/x19 at P0x1454, restores them at P0x1500, restores x30 and sp at P0x1508, and returns at P0x150c. Instruction evidence and native instructions are retained beside the indexed verdict. These addresses belong to post-BZEDvA; post-JJoagQ has its own native layout.

The atetframe114 finalizer exited before landing or saving the worktree because it requested the missing atetframe108 native proof object. The completed load and its durable index entry remain available. This task recovered the mapping and compared the available atetframe110 proof object. Remote master 2906eaf56f8a and the local/origin references do not contain candidate 7f38dc1d02; landing-status.json records the complete hashes. The other fifteen frame-group requests were conditional on that landing and retain their existing verdicts.

| Application / named scope | Accepted before | Accepted after on landed source |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1 |
| BCC | 0 named | 0 named |
| Cilium | 0 named | 0 named |
| Katran | 0 named | 0 named |
| OTel | 0 named | 0 named |
| Tracee | 0 named | 0 named |

The candidate source and commits were saved with wt.sh drop atetframe114 to /workspaces/kprog-raw/worktrees-saved/kprog-atetframe114-20261206T061231Z, and that worktree was removed. No production change landed in this task. The analysis read the unchanged predecessor tree before removal; analyze.py accepts a restored candidate source tree for replay. No task worktree or background process remains. Raw evidence: /workspaces/kprog-raw/atetframe116/. The atetframe115 handoff is coordinator/cx/atetframe115/atetframe116-handoff.md.

Exact next step: restore the saved candidate chain in a fresh task worktree. Trace caller x19's origin and its value and tag through P0x1454's full-width save, P0x1500's restore, P0x1508/P0x150c's return, and P0x558's address lowering. Prove the native base and scalar offset before carrying their facts into the lowered load. Make the corresponding faithful lowering change, regenerate post-BZEDvA, compare with its retained 7f38dc1d02 B using bsame.py, and load only a changed unindexed B once. Coordinate this evidence with atetframe115's post-JJoagQ return-restoration work. A gain permits landing and then the other fifteen requests.

Blockers: none for recording this verdict. The measured static typing refusal is the next compiler issue. The missing atetframe108 proof affected the former finalizer only.
