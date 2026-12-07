Formal292 aligns PUSH RSP and stack preparation proofs with current exported temporary names. Production changes: 0.
ed4f219d79ffcdca125ed09ded1517a27524a93b — Align PUSH RSP proofs with current exported temporaries (five proof files +16/-16; signature record +80).
0532e05a199e8f074331231109e88a9046cc7c4a — Align PUSH stack preparation proofs with exported temporary names (two proof files +8/-8; signature record +26).
RSP temporaries 294/295/296 become 326/327/328; stack preparation temporaries 292/293 become 324/325. Theorem names, higher conclusions, native-state assumptions and proof terms are preserved; seven source-shape signatures are recorded.
Previous full check at fdcf6300138f1c1e88f0acd0c5d513493d6f58d5 exited 2 at X86ProducerPushRspSource.lean:56:17.
First full check at ed4f219d79ffcdca125ed09ded1517a27524a93b exited 2 at X86ProducerPushStackSource.lean:62:85; the aligned RSP chain built successfully.
RSP axiom report: exit 0; nine declarations; dependencies propext, Classical.choice, Quot.sound. New axiom declarations / unfinished proofs in changed modules: 0 / 0.
Full make check at 0532e05a199e8f074331231109e88a9046cc7c4a: exit 2; first failure KProgFormal/ClightRefinement/X86ProducerPushStorageSource.lean:80:116: Application type mismatch: The argument.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash differences: 0/571 application sources; 0/6 scoped witnesses.
Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).
Exact next step: Migrate KProgFormal/ClightRefinement/X86ProducerPushStorageSource.lean at line 80 and its direct consumers to the current export in dependency order; preserve theorem names, higher conclusions and native-state assumptions; commit signatures and run make check.
Extended axiom report: {"declarations": 15, "dependencies": ["Classical.choice", "Quot.sound", "propext"], "exit_code": 0}.
No background check remains. Status: /workspaces/kprog-raw/formal292/check2-status.json; log: /workspaces/kprog-raw/formal292/check2-build.log.
Evidence: kprog/results/verify-tasks/formal292/ and /workspaces/kprog-raw/formal292/. Proof-only shared-tree task; no worktree was created. Blockers: the recorded first failing proof module.
