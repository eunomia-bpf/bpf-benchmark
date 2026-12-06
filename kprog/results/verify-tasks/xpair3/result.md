Completed xpair4 continuation in inherited xpair3 worktree; measured-cause completion alternative reached.
Saved production candidates (unlanded):
- 995e40befc Restore private frame lifetime reuse for x86 lowering (+13/-1 production lines).
- 76e99b9d8f Begin saved x86 representative lifetimes at their defining store (+5/-6 production; +47 test lines).
- 2c12265395 Use ordinary SSA lifetimes for private x86 typed representatives (+5/-6 production).
Named counts: Tracee 0/2 -> 0/2. Existing x86 census 299/385 remains; no census ran.
post-jFjsww: entry/helper frames 464/16 bytes, 45 direct private cells, peak live 43; refused B60413, processed 371055. First refusal reaches recorded native string read P0x1f39.
post-8wjan3: frame 400 bytes, 54 direct private cells, peak live 54; refused B51331, processed 28101. First refusal remains destination P0x2194, exclusive end 32537 for value size 32536; independent recorded native source boundary P0x2190 not reached.
Both completed generations were reused; no regeneration or repeat load. xpair3 loaded post-jFjsww once; xpair4 compared, claimed (1 reserved), loaded post-8wjan3 once and indexed its refusal. Named/array typed-state checks each passed 6144 cases in xpair3; xpair4 reran none.
No acceptance gain; wt.sh drop xpair3 saved the three candidates under /workspaces/kprog-raw/worktrees-saved/kprog-xpair3-20261206T224838Z/ and removed the worktree.
Next: if generator precision work continues, restore those commits in a fresh worktree and preserve the P0x215f u32 sum through P0x2163/P0x216a into destination P0x2194 with exact wrap and high-word semantics. Generate only post-8wjan3, compare this retained B, and claim/load a changed B once. The post-jFjsww frame objective is complete; its first refusal now matches the native record.
Blockers: zero acceptance gain; destination SSA relation still absent, and both native source contracts retain independent semantic refusals. No background job, pending claim or worktree remains.
Receipt: /workspaces/repository/kprog/results/verify-tasks/xpair3/README.md. Raw records: /workspaces/kprog-raw/xpair3/.
