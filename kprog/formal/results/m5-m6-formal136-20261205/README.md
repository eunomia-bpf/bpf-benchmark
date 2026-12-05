# Exported-source closure recovery

8d92f0490c425f753123ce72df34aa1a8a1d7776 Prove exported memset boundary tail transitions; 172	0	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetTagTransferBackedge.lean

f2739fd39fbabf90ca4ad2d59325f8928752b3a8 Migrate memset transfer loop to exported boundary tail; 41	53	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetTagTransferLoop.lean

ce954246a177bc59be46dda13c732620acffb48c Preserve memset transfer address through tag store; 5	0	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetTagTransferStore.lean

d9e5dbe835dae352617a0951a03d668ac732027d Compose the two exported aligned memset transfers; 68	63	kprog/formal/KProgFormal/ClightRefinement/Arm64MemsetTagTransferComplete.lean

Checks: loop-continuation=1, complete=0, backedge=0, backedge-launch-failed=134, backedge-reserved-name=1, complete-first=1, backedge-syntax=1, backedge-helpers=1, loop=0.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: The boundary tail, transfer loop, store address observation and completion modules pass and are pushed. Closure is running: read /workspaces/kprog-raw/formal136/closure.rc and closure.log. If it passes, start setsid nohup bash /workspaces/kprog-raw/formal136/full.sh > /workspaces/kprog-raw/formal136/full-driver.log 2>&1 < /dev/null & and record its PID; read full.rc/full.log and check.rc/check.log. If closure fails, migrate its first failing direct dependent. Full lake build and make check have not started. M6 remains complete: all 662 retired paths absent and all 1240 frozen files unchanged; existing cleanup-log.md:393 entries apply. No new removals.

Background jobs: {"closure": {"pid": 125338, "state": "Ss", "output": "/workspaces/kprog-raw/formal136/closure.log", "expected_finish_utc_estimate": "2026-12-05T19:27:08.059532+00:00"}}

Receipt: kprog/formal/results/m5-m6-formal136-20261205/.
