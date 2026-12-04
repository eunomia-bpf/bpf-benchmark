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

## Completed frame and fill-value repair

Production landed and pushed as `788447ad7978b8fbd0810570a027ba6b40141726`. The selected Tracee cohort retains 4/4 acceptances with zero losses. All four newly generated objects differ from their immediately preceding retained B and received one claimed first load. The xbig8 compatibility objects also compare different. Native proof objects are byte-identical to their retained predecessors. Full application totals remain the coordinator census.

| Request | Default MIR frame | Selected MIR frame | Checker stack | Processed | Verdict |
|---|---:|---:|---:|---:|---|
| post-GGEWu5 | 600 | 504 | 504 | 11651057 | accepted |
| post-q5UtGl | 720 | 464 | 456 | 2056446 | accepted |
| post-rPCXXl | 480 | 480 | 480 | 1009521 | accepted |
| post-lWi6aF | 432 | 432 | 432 | 13735398 | accepted |

The compiler retains scalarized tag words for fitting frames and materializes unresolved words around fused copies for oversized frames. Bounded native fills retain explicit stores and their native fill values in the checker's map state. The earlier frame-choice candidate was refused at B705608 after 16777217 processed instructions; its branch and register window is retained in value-fill-refusal-window.txt. The final candidate retains both xbig acceptances while restoring both target frames. Design basis: specialize the faithful interpreter to P before the stock verifier checks B.

A fixed-size builtin-memset candidate stopped at the compiler's unsupported builtin error. No B from that candidate was loaded. The final implementation uses the existing numeric iteration and direct stores. Focused checks preserve 8192 dynamic tag-word triples and one constant case, and match packed spill instructions for two inline debug locations.

The original worktree expired and the reaper saved its patch at /workspaces/kprog-raw/worktrees-saved/kprog-xregress4-20261204T041717Z/. Recovery applied the tested patch to the current master. The only changed generator definitions in that newer base concern cgroup entries and arm64 provenance; these Tracee requests use neither path. The production header and active x86 compiler definitions match the tested candidate. value-fill/landing-source-check.json records that comparison. Production diff: +43/-16 compiler lines and +3 freeze-record lines.

Loads use kprog/verify source `c4c23129140ceb7bb097f8e7c622f742b21da470`. Loader hashes before and after loads agree. The checker, kernel, loader and native P have no task changes. No performance run occurred.

Next: the coordinator census can adopt the landed B and indexed verdicts from value-fill/programs.json and value-fill/contexts/. Raw B objects remain under /workspaces/kprog-raw/xregress4/value-fill/gen/. All generation, verification and landing jobs have completed.
