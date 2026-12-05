# Exported continuation proof migration
23 proof commits are pushed; all 23 changed modules pass their focused Lean checks. The original five named failures pass. Runtime-source changes 0; new admissions 0; generated B 0; checker loads 0; timing runs 0.
Application proof inventory (modules/theorems): Cilium 568/4731 -> 568/4731; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. These are application-named proof declarations, not program-acceptance counts.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; new complete obligations 0/0/0. M5 remains open.
M6: 662/662 retired paths absent; 1240/1240 frozen hashes match; 140 canonical C headers retained. Additional removals 0; existing cleanup-log.md:393 retirement entries apply.
Two original arm_source identities remain unresolved: Arm64CiliumCallerMemoryWriterPrefix.arm_source and Arm64CiliumCallerMOVMemoryWriterPrefix.arm_source. Their original armBody/parts.otherArm assignment was removed by the current export. declaration-audit.json retains both exact original statements and removal commits. No current declaration is counted as proving either original identity. Restoring a new detached statement about a constructed assignment would not resolve their actual-source identity.
The materialize_end proof explicitly states the current register-selector premises. end_bound derives them from its existing Fin 31 register input. All other edits align exported temporary names, source continuation nodes or composed transition counts.
Verification source at snapshot: c33e8789de46d5cf846eccca28fd6a082e260818. The original 67-target closure plus the changed modules' direct dependents has 94 unique targets. closure4=running; full lake build=not started; make check=not started. Earlier failed builds retain their own logs and statuses.
Background driver PID 899830; outputs under /workspaces/kprog-raw/formal123/: closure4.log/rc, full.log/rc, check.log/rc. Estimated closure finish 2026-12-05T13:35:36.911520+00:00; full pipeline estimate 20-60 minutes after it starts. No session waits for the job.
Exact next step: read closure4.rc and closure4.log. On exit 0, its driver automatically runs full.sh; collect full.rc, check.rc and full-source.txt after that pipeline finishes. On exit 1, migrate the first failing modules shown below, check their direct dependents from dependents.json, then rerun the closure. Start from /workspaces/repository/kprog/formal/results/m5-m6-formal123-20261205/closure4.sh, module-checks.json, declaration-audit.json and final-status.json. The two original arm_source identities require an explicit source-identity migration decision; they remain uncounted.
error: KProgFormal/ClightRefinement/Arm64MemsetSource.lean:166:2: Type mismatch
error: KProgFormal/ClightRefinement/Arm64ProgramEntryOrdinaryMovePath.lean:78:30: Application type mismatch: The argument
error: KProgFormal/ClightRefinement/Arm64ProgramEntryOrdinaryMovePath.lean:124:27: Application type mismatch: The argument
Unrelated dirty paths, including results/m5-cilium-caller-export/packaging.json, are preserved. Pending task proof edits: none.
Proof commits:
74d3b480815bd74ab3e1d99f423bb49952979b8a Align CMP RHS proof with exported helper transition count
e19e5563ef3ddeebf09cad0d16d1dfe36e061edf Align LSL1 proof with exported scalar-read transition count
7c072a77f7519e998c3889e79a506a90c788e3ed Align NONE proof with exported scalar-read transition count
52f56796ebf13e3b00a50a2dc1fb5b12a2e5b561 Align postindex proof with exported temporary identifier
54731eac2630912c1cf635bc21bf2245281061f5 Align FMOV numeric proof with exported switch case
a63ce0698827cf24d9b358ad6a5e04f28d80b117 Compose CMP prefix with current exported transition counts
e7ca1c6bee33514cd7527010681721c7ad18492e Compose ORN prefix with current exported read transition counts
aa3df96e9d995b770b3b2d2585cf6bab1b3c59c1 Derive packet-end materialization from the current register selector
88c48c5deaff518bf44ef6ffefbce96bcbea56cb Preserve FMOV store entry through the current call temporary
0cbff55cad6b88eb32105cbe5c53af14523b23e3 Align MOV postindex proof with exported temporary identifier
80c159919e969ffaa015697f35b5949965316eae Preserve FMOV vector-store proof through current exported temporaries
c511940055e3589fbb3ccaac85610b4bec9af072 Compose packet-end helper with current materialization transition count
73e31447242843886dd9c32ac81e25a1629e3f51 Compose linked return suffix with current exported transition count
06636b7f61bb0c73043e29169f9c6dcf4506109d Align CMP flag-store proof with exported pointer temporaries
0e227aa4afb2c5dc102e6963318834801875f52c Compose ORN RHS call with current LSL1 transition count
90f4f022bb5127c73eb7b85ba67d24ff44495ee2 Align linked helper setup with the current exported continuation
62b101579b69fd2be5e43005d5a6cf6bac9d60af Compose MOV writer suffix with current exported transition counts
dfe1e163b42ec6e1485a5149fee1c474c34952b3 Align linked helper entry with the current exported continuation
1901edf4ccf4578437241e407ad7ee92b1f505ca Align linked stack-helper entry with the current exported continuation
97b4c95e027fa8cab3c93f31b468d4c2df084ade Compose CMP body with current exported operand transition counts
90d4d3f848a92cc4a31ce9f38e4cdb08f1a63516 Align linked ABI base proof with the current exported continuation
fccdcb67de90e932ac3bb97df6eaaf5be5d3be4e Compose ordinary-move entry with the current exported transition count
19ea233d4fc4a34d9b840bf7170987761187d538 Compose CMP call and entry with current exported transition counts
