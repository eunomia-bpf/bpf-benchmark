Formal278 completed parity proof alignment and the full check's first failing stage.
Proof commits:
006421d92302f47d3055e171c0385aa965ab7d94 — Align parity writer proof with the current Clight pointer temporary (7 added / 7 removed proof lines).
74d4e829fd81bfd026c30945771914885771d01a — Align parity selection and continuation proofs with the current Clight fragment (7 added / 7 removed proof lines).
Production source changes: 0. Proof changes: 14 added / 14 removed lines in X86ShiftFlagPF.lean.
The writer uses the current parity fragment ALU_REG_94 and pointer temporary _t'199; its selector keeps _t'71 and _t'70. The temporary exclusion list changes from [_t'71, _t'70, _t'207] to [_t'71, _t'70, _t'199]. Overflow exclusions remain [_t'204, _t'205, _t'206, _t'207, _t'208]. signature-comparison.json records every changed statement and both lists. All 30 declaration names, other hypotheses/conclusions and transition counts are retained. New axioms / unfinished proofs: 0 / 0.
Targeted writer check resolved four writer/internal errors and left the four selector/continuation errors. Targeted parity-module check after the second group passed (97 jobs), including internal, select, temps, resume_parity and route_through_parity.
make check at 74d4e829fd81bfd026c30945771914885771d01a exited 2, finished 2026-12-07T17:20:19.716501+00:00. No background jobs remain.
First full-check failure: KProgFormal/ClightRefinement/X86LogicFlagStores.lean:45:0, cf_source, not a definitional equality. Ten module errors were recorded at lines 45, 46, 48, 49, 145, 146, 148, 149, 265 and 266.
The completed check also reports 32 errors in KProgFormal/ClightRefinement/X86ShiftWriteback.lean; check-failure.json records all 42 errors across both modules. The named next step remains the first failure in X86LogicFlagStores.
Inventory before -> after (modules/declarations): Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. This is the declaration inventory, not verifier-acceptance counts.
Compared 571 application-source hashes and 6 scoped-witness hashes: 0 / 0 changes. O1/O2/O4 remain 4/1/1. Retained OTel 1/1 and Tracee 4/4 verdicts stay recorded. New B generations / comparisons / loads: 0 / 0 / 0.
No task worktree was created: the task directs formal-only edits and commits in the shared tree.
Blocker to a passing full check: X86LogicFlagStores source identities still differ from the current Clight export.
Exact next step: read /workspaces/kprog-raw/formal278/check-status.json for final check status if needed, then migrate X86LogicFlagStores.lean in dependency order starting with cf_source at line 45 and its actual exported pointer temporary, followed by of_source, zf_source, parity_source and the SF fragment at line 265. Preserve theorem names and other hypotheses/conclusions, record actual temporary exclusions, and run make check once after the corrections.
Evidence: kprog/results/verify-tasks/formal278/; raw logs and statuses: /workspaces/kprog-raw/formal278/check-build.log and check-status.json.
Initial receipt committed and pushed: d9385ffd97286ffa38ec680f14920ba3608eba20 — Record parity proof migration and the next logic flag source mismatch.
