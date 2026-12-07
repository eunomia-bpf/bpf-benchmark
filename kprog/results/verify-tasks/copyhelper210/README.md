Copy/fill candidate verdict and processing-limit diagnostic

Candidate 7e9c731a605dd46d1504156911f7ff8058604e3c remains unlanded. Its existing remaining-count identity follows kprog/docs/design.md: “交给 stock eBPF verifier 做它平常那套安全分析”. This session changes no production source and performs zero generation or verdict loads.

The copyhelper209 pipeline exited 0. Executable comparison against copyhelper208 marked both named objects different. post-fg2gAp received its one indexed verdict load: B at 7e9c731a60 refused at B102612 after 16,777,217 processed instructions (limit 16,777,216), reported stack 488+0 and entry frame offset 480 B. post-vGBOlO reused that indexed refusal with zero additional loads. Verification source was 7e9c731a60. No completed claim or verdict load was repeated.

Instruction evidence: B102612 is r2 = -168 and has DWARF source line zero. B102613 maps to generated C6548, X86_SIM_L_STACK_READ(-168, X86_WIDTH_64), at native P0x93c: mov rdx,QWORD PTR [rsp+0x80]. Native P0x944 next adds 0x10. The processing-limit stopping location alone does not identify the source of repeated state exploration. instruction-evidence.json retains the executable fields, line records and checker tail.

Previous verdicts remain: B at b57d316b38 refused at B10100 / P0x10b0 after 3,447,757 processed, stack 488+0; B at d49ffc61fe refused at B10100 / P0x10b0 after 3,447,924; B at 4dafebaa2e refused at B41594 / P0x853 after 4,925,200. The current B reaches the processing limit beyond the earlier interval refusal. No acceptance is claimed.

Counts before -> recorded after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8. Application-wide counts remain the coordinator census's responsibility.

The single permitted processing-limit state diagnostic is running as PID 1376355 (vng child 1376358), started 2026-12-07T09:28:48Z, on CPUs 8-11 with a 16 GiB guest outside the generation memory limit. It is diagnostic only and leaves the indexed verdict unchanged. The guest uses /workspaces/repository/kprog/verify/verify_guest.py; diagnostic-identity.json records its source commit and equality to the candidate's verification source. Expected completion approximately 09:40Z; this is an estimate. Outputs: /workspaces/kprog-raw/copyhelper210/diagnostic/{exit,analyze.exit,full-state.log.gz,histogram.json,diagnostic-summary.json,guest.log}. The driver compresses the full state log after analysis.

The copyhelper209 worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper209-20261207T092917Z and removed. Candidate objects and proof objects stay under /workspaces/kprog-raw/copyhelper209/gen. Compiler intermediates under /var/tmp/kprog-tmp/copyhelper209 and copyhelper210 remain available for the pending instruction mapping; remove them after diagnostic evidence is complete. No copyhelper210 worktree was created because no further production change has been selected.

Exact next step: after PID 1376355 exits, read diagnostic/exit and analyze.exit once and map histogram.json's most visited instructions using the 7e9c731a60 renderer and the retained object's DWARF5 zero-based file table. Keep B102612's zero line distinct from B102613's P0x93c mapping. If analysis failed, finish analysis of the retained full-state.log, without another load. Select the next semantics-preserving interval/type representation change at a measured instruction, restore the saved candidate in one new task worktree, generate only post-fg2gAp and post-vGBOlO, compare with bsame.py, and claim/load each changed reserved B once. Land only after the named requests gain.

Blockers: no external blocker. The diagnostic is the only running step; this session ends under the no-wait rule.
