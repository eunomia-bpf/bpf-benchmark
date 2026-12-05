Completed achain11's measured-cause endpoint; acceptance remains 0/1 for the named arm64 Tracee request post-pG39bL. No production change landed. Zero generation and zero loads.

New evidence: B19372 R1 and fp-416 match in all 80 paired retained samples; B19373 matches in all 79 paired samples; B19299 R3 and fp-416 match in all 80. The spill reload already retains scalar identity. Native x14 is an address loaded at P0x2900/P0x2948, not an established numeric counter.

Next step: trace source progress at P0x3544, P0xd50 and P0x34d4 to establish a faithful numeric bound before changing traversal lowering. Start with kprog/results/verify-tasks/achain11/identity-evidence.json and /workspaces/kprog-raw/achain11/{spill-map.json,P-disassembly.txt,audit_identity.py}; restore the six patches from /workspaces/kprog-raw/worktrees-saved/kprog-achain6-20261205T133636Z/ in a new task worktree.

No pending jobs or expected finish time. Worktree achain11 was dropped after reconstruction and whitespace checks. The retained B's processing-limit refusal stays indexed at 4c50b016f411b645d4a35bb4912f275209cb5539. Blocker: source equality across distinct native reads and a traversal induction bound have not been established.
