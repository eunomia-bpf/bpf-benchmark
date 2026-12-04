# x86 fused-copy tag storage and frame allocation

The adjacent frame-growth change is 8630a1ba4411dd849634d7c1273acc39a5e84c66, as established by the four source-point generations in ../xregress3/README.md. Its parent frames for post-GGEWu5 and post-q5UtGl were 512 and 456 bytes; the change produced 600 and 704 bytes. These source-point results are retained without another load.

The selected Tracee cohort retains 4/4 accepted before and 4/4 after this unlanded work. Full application counts come from the coordinator census. BCC, Cilium, Katran, OTel and Tetragon have zero selected requests.

| Candidate | post-GGEWu5 | post-q5UtGl | post-rPCXXl | post-lWi6aF |
|---|---|---|---|---|
| copy-cells | accepted | accepted | generation error: inline DILocation on selected spill | refused B1053952, 8846 processed |
| nibble-cells | accepted | accepted | accepted | refused B1053952, 8846 processed |
| two-phase-cells | accepted | accepted | accepted | refused B1053864, 8846 processed |
| readonly-cells | retained accepted | retained accepted | accepted | refused; exact summary in verdict records |

The completed candidate target frames are within 512 bytes. Copy-cells has MIR frames 504 and 464; checker stack depths are 504 and 456. The refusal text for post-lWi6aF is `verifier bug: backtracking idx -1`. The short register/branch window identifies the event_data_map byte-store tag dispatch. No P-side failure is established by these logs.

Copy-cells materializes unresolved private tag words around fused scalar copies. Nibble-cells restores constant nibbles in each word. Two-phase-cells collects the constants before materializing any word. Readonly-cells uses a read-only storage operand. The selected LDW32/STW32 spill parser now recognizes inline debug locations; two representative inline locations generate the same packed machine instructions as numeric locations. Identity-store compilation is the current continuation.

All completed generated native proof objects compare byte-identical to the retained predecessors. Native P and the checker have zero changes. No timing run occurred. Design basis: specialize the faithful interpreter to P before the stock verifier checks B.

Programs.json records generation, B sizes and hashes, native proof equality, comparison and verdict identities. Each changed B is claimed in the shared index before its first load and added afterward; retained canonical B reuses its existing verdict. The per-candidate directories retain source patches, generation records, full compressed first-load logs, comparisons and verification hashes. Loads use kprog/verify source at c4c23129140ceb7bb097f8e7c622f742b21da470 and verify-b SHA-256 8451b86df974ec724cf3c7ebcf1d354b4b90aa89002c191351c9dfd218929a96.

Raw output: /workspaces/kprog-raw/xregress4/. Compiler intermediates are under /var/tmp/kprog-tmp/xregress4/. The task worktree is /var/tmp/kprog-worktrees/kprog-xregress4/.
