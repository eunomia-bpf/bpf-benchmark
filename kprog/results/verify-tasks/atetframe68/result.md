06450c92b6 — Track immediate sources in physical spill provenance (production candidate; unlanded, saved).
Generation and collection exited 0; executable comparison differed; one reserved claim and one load produced an indexed refusal. This session performed lookup only.
Tetragon post-BZEDvA 0/1 -> 0/1; frame group 0/16 -> 0/16. Other applications: zero generations/loads; no census refresh.
B at 06450c92b6: refused, 59,158 processed, stack 488, first refusal B594709. P mapping: P0x430 stur w8,[x22,#63]; B reloads fp-472 as scalar zero before adding 63. Last logged fp-472 store maps to X22/X21 restoration from SP+16.
HTTP PID 215783 stopped after command-line verification. Worktree atetframe64 saved and dropped; nine candidate commits preserved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe64-20261206T012439Z.
Next: restore those nine commits in a fresh task worktree; trace fp-472's physical spill component and reaching definitions through the X22/X21 restore, preserving the source address provenance at P0x430. Compare changed post-BZEDvA B with its retained object before one indexed load. Land only after gain, then process the remaining frame requests.
No background PIDs or infrastructure blocker. Remaining blocker: candidate retains a scalar address base at P0x430.
Receipt: kprog/results/verify-tasks/atetframe68/README.md; raw: /workspaces/kprog-raw/atetframe66/ and /workspaces/kprog-raw/atetframe68/.
