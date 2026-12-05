# post-7iw23e stack-frame reduction

The named step is complete with slot evidence and two recorded candidate verdicts. post-7iw23e remains refused. No production change was landed.

Candidate commits:
- 61c6a1ae65 Open arm64 frame representation paths for post-7iw23e (two freeze rows).
- 3de2acc920 Pack arm64 stack tags after the first sixteen cells (5 production additions, 5 deletions).
- 4be5bc045d Store arm64 stack representatives at each selected update (final net production diff against starting master: 2 additions, 2 deletions).

The retained B at c5c11908bf reaches B14225, stack write -520, with complete offline frame depth 536 bytes. slots.md identifies the deepest three live temporaries and their native source values. Candidate 3de2acc920 has frame depth 512; one Spark1 KVM stock-checker load refused at B13534 after 16777217 processed instructions. Candidate 4be5bc045d has frame depth 456; one Spark1 KVM stock-checker load refused at B12892 after 16777217 processed instructions, 1440748 total states and 1549 peak states. Each B was compared with bsame.py, claimed once, loaded once, and durably recorded with vindex add. Verification tool commit c65d03ba6587a59916d4e33853e8757c12664b10. Generation used a 6 GiB limit per process; Spark guest loads had no such limit. Both load runs completed with exit status 0 and retained refused verdicts. P and the checker were unchanged.

Counts before -> after: cohort 32 -> 32/43; arm64 Tracee 25 -> 25/31; arm64 Tetragon 0 -> 0/2; x86 Tracee 7 -> 7/8; x86 Tetragon 0 -> 0/2. Accepted requests were neither generated nor loaded.

wt.sh drop copyhelper46 saved the worktree commits at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper46-20261205T085033Z and removed the worktree. The final two-line source delta is source.patch. Both generation and load jobs, collectors and transfer servers have completed; no task background jobs remain.

Exact next step: create the next task worktree, apply source.patch and open its freeze rows, then diagnose post-7iw23e's processing limit with the 456-byte representation. Start from candidate-b-tail.txt, verdicts.json, /workspaces/kprog-raw/copyhelper46/gen-arm64b/arm64_qemu_corpus_19700101_000002_713901-post-7iw23e/trusted_arm64.bpf.o and its retained compressed log. B12892 shifts r6 left by 32; identify the earlier branching/loop state multiplication while preserving source values. Compare any new B against this retained B before claiming/loading; its existing refusal needs no repeat load. Land only when the named request gains.

Blocker: stock-checker processing limit, after the frame now fits. The two candidate verdicts remain attached to their exact B and source commit.
