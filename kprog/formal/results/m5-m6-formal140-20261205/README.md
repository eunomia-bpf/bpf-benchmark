# Exported memcpy aligned transfer-loop proof migration

cc87b80d9bae11a5eb6a4f16c27618f2f43fb3b0 Prove exported memcpy aligned advancement and early exit; 132	0	kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyTransferAdvance.lean

Checks: advance4=1, advance3=1, advance9=0, loop2=143, direct2=1, direct=1, advance=1, advance6=134, advance8=1, advance7=1, advance2=1, loop=134.

Application inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.

O1/O2/O4 retained scoped witnesses: {'O1': 4, 'O2': 1, 'O4': 1} -> {'O1': 4, 'O2': 1, 'O4': 1}.

M6: 662 retired paths; present 0; 1240 frozen files; changed 0; 140 canonical headers. Additional removals 0; cleanup-log.md:393 prior entries apply.

Runtime changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.

Next step / blocker: The explicit exported advancement helper passed advance9 (exit 0) and is pushed. Finish loop3; if it passes, commit Arm64MemcpyTransferLoop.lean, check Arm64MemcpyTransferCopyTag and rerun closure.sh. The downstream iteration/sequential proofs still describe unit increments and fourteen inactive iterations; migrate them to the exported aligned step (counter 0 -> 8, then early exit at 8) when reached. Full build and make check start only after closure passes. The earlier advance5 job is retained as an inherited detached diagnostic, not a new validation. No runtime code or bytecode changed.

Background jobs: {"advance5": {"pid": 178645, "state": "Ss", "output": "/workspaces/kprog-raw/formal140/advance5.log", "expected_finish_utc_estimate": "2026-12-05T20:39:59.727907+00:00"}, "loop3": {"pid": 183159, "state": "Ss", "output": "/workspaces/kprog-raw/formal140/loop3.log", "expected_finish_utc_estimate": "2026-12-05T20:39:59.730004+00:00"}}

Receipt: kprog/formal/results/m5-m6-formal140-20261205/.
