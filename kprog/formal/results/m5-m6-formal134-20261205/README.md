# Exported-source closure recovery

015c1404e35f06678ba1663da3e32cc231391db2 Align FMOV numeric refinement with exported source statement; 2	2	kprog/formal/KProgFormal/ClightRefinement/Arm64FmovNumeric.lean

Checks: fmov=0.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: Read /workspaces/kprog-raw/formal134/closure.rc and closure.log. Arm64FmovNumeric and its direct dependent Arm64FmovStoreEntry passed (fmov.rc=0); the proof is committed and pushed as 015c1404e35f06678ba1663da3e32cc231391db2. closure-driver.sh automatically starts full.sh after closure exit 0. Then read full.rc/full.log and check.rc/check.log. If closure fails, fix its first failing proof and check direct dependents, committing each passing module. Preserve /workspaces/kprog-raw/formal129/flagmemory-pending.patch. M5 remains open until full lake build and make check pass. M6 has all 662 retired paths absent and all 1240 frozen files unchanged; cleanup-log.md:393 prior retirement entries apply.

Background jobs: {"closure": {"pid": 91617, "state": "Ss", "output": "/workspaces/kprog-raw/formal134/closure.log", "expected_finish_utc_estimate": "2026-12-05T18:42:22.591372+00:00"}}

Receipt: kprog/formal/results/m5-m6-formal134-20261205/.
