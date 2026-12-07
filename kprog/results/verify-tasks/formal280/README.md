Formal280 aligned logical flag ordering and register-write refinement proofs with the current Clight export.
Proof commits:
42e7d66f8b23ac7e39fdb2292aa0e58397c0be22 — Align logical flag ordering with current Clight pointer temporaries (9 added / 9 removed proof lines).
bec2538a51194e60a5faf05ddc6d9004aaf4b7b4 — Align register write refinement proofs with current Clight fragments (19 added / 19 removed proof lines).
8527d07913e7b2de2af978bb651c5fef37a03ca2 — Align RSP release value temporaries with exported names (2 added / 2 removed proof lines).
Production source changes: 0. Proof changes across commits: 30 added / 30 removed lines in five modules.
Flag pointer temporaries: 204..200 -> 196..192. Register-write fragments: ALU_REG_109/110/111/116 -> ALU_REG_119/120/121/123. RSP byte temporaries: 161..163 -> 159..161; reverse-materialization: 147..149 -> 145..147; release reads: 143/144 -> 141/142. Release value temporaries: release_old/new__5 -> release_from/to__5.
All 60 declaration names remain. signature-comparison.json records old/new statements, definitions and temporary exclusions. The six changed statement signatures name exported fragments; all other statement text is unchanged. Full-source comparison records only exported fragment and temporary substitutions. New axioms / unfinished proofs: 0 / 0; the five edited modules contain zero axioms and zero unfinished proofs.
Previous full check at 3317045fb0754f23db5e5d6185f0afc1638a9c37 exited 2 at 2026-12-07T17:34:07Z with 19 errors in five modules; first error X86LogicFlagOrder.lean:146:30.
Targeted logical flag ordering build passed. Targeted writeback build passed X86FullWidthStorage, X86RegisterWriteRspByte and X86RegisterWriteRsp; X86RegisterWriteRspRelease recorded three errors at lines 100, 138 and 173 before the release value temporary alignment in 8527d07913. The new full check includes that correction.
make check at 8527d07913e7b2de2af978bb651c5fef37a03ca2 is running as PID 1851047 (started 2026-12-07T17:46:25.912712+00:00); expected completion within several minutes. Raw log: /workspaces/kprog-raw/formal280/check-build.log; final status: /workspaces/kprog-raw/formal280/check-status.json. First error: KProgFormal/ClightRefinement/X86WordStorage.lean:28:0, Not a definitional equality: the left-hand side.
The check runs with the Rust environment, CPUs 16-19 and LEAN_NUM_THREADS=2. No task worktree was created: the prompt directs proof-only shared-tree edits with csub/commit.sh.
Inventory before -> after (modules/declarations): Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are proof counts. O1/O2/O4: 4/1/1 -> 4/1/1.
Compared 571 application-source hashes and six scoped-witness hashes: 0 / 0 changes. Retained OTel 1/1 and Tracee 4/4 checker verdicts stay recorded. New B generations / comparisons / loads: 0 / 0 / 0.
Exact next step: Read the final check-status.json once, then align KProgFormal/ClightRefinement/X86WordStorage.lean starting at line 28 with the current export, preserving theorem names and semantic statements. Keep this check's verdict and log as its own record.
Blocker to recording a passing full check: the recorded first failing proof module.
Evidence: kprog/results/verify-tasks/formal280/; raw stages: /workspaces/kprog-raw/formal280/.
