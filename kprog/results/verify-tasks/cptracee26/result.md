cptracee26 complete: retained candidate verdict recovered and first refusal mapped. No production change landed.
Tracee post-3EJcuD named-request acceptance: before 0/1; after 0/1. No whole-application census.
B at 579e48c3a1 (source end/verifier 690735d7f1): refused B64313, processed 3,482,258, stack 472+16. Prior B at 13a7e84ca3 keeps its B59943 refusal.
Measured cause: P0x2510 MOVZX ESI, BYTE PTR [RDX+RCX], loop P0x2501. Map proc_info_map has value size 368; checker base offset 280 plus index [0,4094] reaches 4374 for a one-byte load.
bsame: different from dd10f34f...; claim exit 0 retained. New generations 0; new loads 0. Predecessor loaded this changed B once at 22:10Z before reboot.
Restored/saved commits: 764fe86cb9 count-preserving lowering; ea0ef7d96f numeric map-copy iteration; 7060576357 remaining-copy iteration; d3e9a6c5ee mixed-width spill preservation; 9e38e8ecc0 scratch fixture; 8b8512d9ff join/backedge fixtures.
Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-cptracee26-20261205T222723Z. Worktree removed; no running jobs.
Exact next step: restore the saved six-commit candidate and trace RDX field provenance and the source-copy extent at P0x2510. Preserve a proved source interval during lowering, or retain a genuine semantic refusal. Compare against the retained candidate before any first load of changed B.
Receipt: kprog/results/verify-tasks/cptracee26/README.md and instruction-evidence.json. Raw evidence: /workspaces/kprog-raw/cptracee26/; original B/log /workspaces/kprog-raw/cptracee25/.
Blockers: no task blocker remains; candidate remains refused. Initial empty HEAD object was repaired concurrently before worktree creation and receipt commit.
