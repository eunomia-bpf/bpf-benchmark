# Exported-source closure recovery

Checks: .

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: Read /workspaces/kprog-raw/formal133/closure.rc and closure.log. The restarted closure is installing the Lean toolchain after the Workspace restart; no new proof verdict is recorded yet. closure-driver.sh starts /workspaces/kprog-raw/formal133/full.sh automatically when closure exits 0. Then read full.rc/full.log and check.rc/check.log; M5 remains open until lake build and make check pass. If closure fails, migrate the first failing exported-source proof and build its direct dependents. Preserve /workspaces/kprog-raw/formal129/flagmemory-pending.patch. M6 recount confirms all 662 retired paths absent and all 1240 frozen files unchanged; prior cleanup-log.md:393 retirement entries apply.

Background jobs: {"closure": {"pid": 26338, "state": "Ss", "output": "/workspaces/kprog-raw/formal133/closure.log", "expected_finish_utc_estimate": "2026-12-05T17:34:24.546788+00:00"}}

Receipt: kprog/formal/results/m5-m6-formal133-20261205/.
