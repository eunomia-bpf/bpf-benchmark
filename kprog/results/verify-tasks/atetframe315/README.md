atetframe315: known helper return now preserves the scalar reaching definition; candidate verdict pending.

Production commits (task worktree; unlanded):
e668d6393a Derive native remaining length from its count and unchanged bound (restored dependencies of 80d914576c).
eba48598be Require scalar reaching definitions for difference induction (restored f336733bb3).
d9c4a1e4dd Preserve scalar induction definitions across known helper returns (32 additions, 5 deletions across lowering, regression test, freeze evidence).

Prior pipeline: atetframe313 completed with bsame same 192c67e8499a6e1714f26588665246b3aa3cea65aabf24f8cdbf225c8ba93774. No claim or load was made. Retained B at 51466d1844: refused at B54705 / P0x1b3c after 3,400,277 instructions, jump sequence 65,537, frame 416 B. Baseline captured resumes: B8061/P0x1a54=2056; B8150/P0x1aa4=2056; B8014/P0x1760=1186; B7999/P0x1760=1182; B8059/P0x1a50=1028. Counts describe the retained capture only.

Cause: the return marker None at P0x1b08 stopped traversal before scalar definition w24 at P0x1ad4, despite the adjacent bpf_map_lookup_elem call preserving x24. The new traversal resolves only an adjacent known helper return with a callee-saved bound register. Unknown calls and unmatched markers keep original lowering. Actual native substitution sites are now P0x1b20 and P0x1b34. Native modular values, full N interval, flags and exits remain. All 128 affected lowering tests passed (23 files; 4 difference-induction tests).

Counts before -> after, named cohort: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. New candidate pending; no production landing.

Background generation PID 1478874; completion PID 1478875; started 2026-12-07T11:34:04Z. Expected generation about 11:39Z, dependent first verdict about 11:43Z. Worktree /var/tmp/kprog-worktrees/kprog-atetframe315 expires about 2026-12-07T14:31Z. Raw outputs /workspaces/kprog-raw/atetframe315/. Previous worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe313-20261207T113151Z.

Exact next step: after completion exits, read finish-status.json, candidate-bsame.txt, candidate-frame.json, load-results.json, vlog.txt and instruction-evidence.json in the raw directory. The detached driver compares with retained B, checks rounded call chain <=512 B, claims a changed B once and loads only reserved keys on Spark1. vindex retained/busy and bsame same stop without load. Generation alone has the 6 GiB limit; guest load does not. Current pod address 10.42.1.20 is used. No repeat load or claim is needed for an indexed result.

If accepted: wt.sh land atetframe315 before TTL, then commit the final receipt and update counts. If refused: record the mapped first refusal, processed count, jumps and most-resumed branches next to the retained result; save/drop the candidate with wt.sh drop atetframe315 and commit the evidence. A frame over 512 B stays unloaded. If a driver phase errors, finish only the missing phase, preserving every existing claim and indexed verdict. No timing or paper changes.

Blocker: generation and the dependent first verdict are running. Receipt kprog/results/verify-tasks/atetframe315/README.md.
