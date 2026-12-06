Candidate cdbe6c87b9c251e3b8a1bb28c0dbd1f9ce5e9617: Lower initialized scalar spill lifetimes into private payload storage. Inherited production candidate, not landed; no new production commit in xlsframe75.
Tracee post-LSEu4v: before 0 accepted / 1 refused; after 0 / 1 (named cohort). Application totals remain with census.
Generation successful, 739.7 s. B differs from all three retained comparisons. Claim reserved (1); one load; refused; index add 0 and lookup retained.
Frame: entry 464 B / rounded 480 B; helper 9 B / rounded 32 B; chain 512 B (prior affine chain 544 B).
First refusal B6416, processed 719: R3 pointer += pointer prohibited. Source line 6798, compiler label LBB0_1783, P 0x1d1d mov rcx,[rax].
Cause evidence: discriminator reload B6408 yields 0..4294967295, mask B6410 yields 0..255, branch B6412 selects tag 4 while R9 is config_map+16; B6416 adds private stack pointer and R9.
Verification source: launcher cdbe6c87b9; shared guest 9945a4dc490f504374a573f5014b15ab89fcad77, matching worktree verify files; file hashes in verification-source-identity.json.
Worktree xlsframe72 saved/dropped; /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe72-20261206T080440Z/. No running jobs.
Exact next step: restore cdbe6c87b9 via wt.sh; preserve discriminator/payload relationship at P 0x1d1d by retaining discriminator lifetimes in tracked frame storage or reconstructing proven definitions, maintain chain <=512 B and semantics, then generate post-LSEu4v, bsame, claim, and load only a different B once.
Blocker: current candidate refused on the measured pointer-type combination. Receipt: kprog/results/verify-tasks/xlsframe75/README.md.
