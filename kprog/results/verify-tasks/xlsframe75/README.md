# xlsframe75: scalar payload frame and type-discriminator verdict

Tracee `post-LSEu4v`: before 0 accepted / 1 refused; after 0 accepted / 1 refused. These counts cover the named cohort; application totals belong to the census.

Candidate `cdbe6c87b9c251e3b8a1bb28c0dbd1f9ce5e9617` generated successfully in 739.7 seconds. Its B differs from the latest retained affine B, xlsframe43, and the retained diagnostic B according to bsame. The shared index returned reserved (exit 1), one stock-checker load returned refused, and index add returned 0. Lookup retains the refusal. This B is not landed. Earlier verdicts retain their artifacts and commits.

The entry frame is 464 B (rounded 480 B), helper frame 9 B (rounded 32 B), total rounded call chain 512 B. The predecessor affine B has entry 512 B, helper 16 B, total 544 B. The new first refusal is B6416 after 719 processed instructions: `R3 pointer += pointer prohibited`.

B6416 belongs to compiler label LBB0_1783 (starts B6403), generated source line 6798, P label `x86_l_1d1d`. P's instruction is `mov rcx,QWORD PTR [rax]`. Source reconstruction from the retained proof object confirms that line 6798 expands the ordinary MOV_LOAD fallback. No additional B was generated or loaded during source reconstruction.

At B6408, R4 reloads a discriminator from private global payload storage with interval 0..4294967295. B6410 masks it to 0..255. B6412 takes its tag-4 branch. R9 remains a config_map value pointer at offset 16. B6413–B6415 construct the private stack base, then B6416 adds R9 to that pointer. This observed tag/payload combination is the next lowering problem. The standard checker and original P stay as recorded.

The launcher came from worktree source `cdbe6c87b9`. Its guest command uses the shared verify_guest.py. Shared master at load invocation was `9945a4dc490f504374a573f5014b15ab89fcad77`; the launcher, guest script and map-shape script match the worktree byte for byte. verification-source-identity.json records their hashes. The 6 GiB generation limit applied only to generation, and the guest ran outside it.

Exact next step: preserve the type-discriminator/payload relationship at the 0x1d1d load while lowering initialized private spill lifetimes. Measure keeping discriminator components in checker-tracked frame storage or reconstructing their proven definitions, with P semantics and the rounded chain <=512 B. Restore candidate cdbe6c87b9 through wt.sh in a fresh task worktree, make the measured change, generate only post-LSEu4v, compare against this retained B, and claim before one load of a different B. No acceptance gain was observed, so no production landing occurred.

The xlsframe72 worktree was saved and dropped at 08:04:40 UTC. Saved patches and commits: /workspaces/kprog-raw/worktrees-saved/kprog-xlsframe72-20261206T080440Z/. The completed generation cleaned its own compiler scratch. Raw evidence and the generated B remain under /workspaces/kprog-raw/xlsframe74/ and /workspaces/kprog-raw/xlsframe75/. No background job remains for this task.
