# formal89 result

c3d88f370f4ef25f1c4dd375e1294172c42cc9f3 Migrate ORN dispatch proof to noncomputable exported handlers
adb46fd8ab2e13fd9cf8121e34f9e0e6e2fcd109 Migrate FMOV operand preservation to exported temporary identifiers
63db1532907f8a40ba677cd7cbcb30170a0389fe Migrate Cilium operand guard to the current width successor
6e1385cc064dff1c396e6936d09d7ba7c67dfc05 Migrate Cilium MOV prefix to the actual exported label loop
84af2a12b9cb76955c435974a406f05cb5c3f52a Migrate FMOV numeric proof to the current exported switch
0290d166d62b3d8aae3387ab3d61d7762d445951 Migrate ORN body input preservation to exported identifiers
b545ddb21057167af59664e8a039dcf5f8786ada Migrate Cilium MOV reader continuations and temporaries
aaf943bac11304a670bd8b45391d42ec2f624d06 Migrate Cilium SP alignment to the exported local temporary
4c262d71d009f6e5e2b5616e28e0b59948f72e08 Prove PUSH source pointer selection through the original register read
ded2a1ee3229eea376a8cc90ee2e0b245d1dc3a5 Migrate FMOV store-entry frame to the current destination temporary
d40819b44db0f50f116f97ad567ec00174b05ce9 Migrate FMOV vector-store proof to exported temporaries
ac4a46fdcec405d59528deb183c8a733b59c7fb4 Migrate Cilium SP preindex to the current source temporary
cab561b992c3060501e03e2a380c6cc898294e9b Migrate Cilium SP entry frame and loop continuation

13 changed proof modules pass focused Lean checks. Production delta 0. Changed-module declarations 127 -> 131; no added admissions.
Application proof inventory (modules/declarations): Cilium 568/4717 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No generation, per-program loads or timing runs.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; all six witness source hashes match; new complete obligations 0/0/0.
M6: 662 retired paths remain absent (233 legacy proofs, 140 generated Lean contracts, 140 JSON inputs, 149 generators); 1240 frozen hashes match; 140 canonical generated C headers retained. Additional removals 0.

lake-full: exit 1, 156.79 s
make-full: exit 2, 67.42 s
lake-second: exit 1, 125.21 s
make-second: exit 2, 20.81 s
lake-third: exit 1, 51.66 s
make-third: exit 2, 34.07 s
Full M5/M6 package closure remains open.

Next: Prove the actual pointer store for stack offset 40 and shared tag-word update at X86ProducerPushExitSource.tailPointerStores, using the source-3 read proved by tail_pointer_select. Compose these heap effects, the tail setup/tag/reload stages and the enclosing exits into X86ProducerPushExit.from_cache; its current unchanged-memory conclusion omits these writes. Then migrate Arm64FmovDispatch.lean to the current noncomputable exported handler, followed by the remaining modules listed in the latest full-check terminal summary. Run lake build and make check and refresh O1/O2/O4 and M6 only after the package closes.
Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean and X86ProducerPushExit.lean, and the latest terminal-module-summary.json. Raw logs and scripts: /workspaces/kprog-raw/formal89.
Background launchers and child PIDs, current states and expected finish UTC: background-jobs.json. This receipt is a snapshot; the PVC logs hold later results.
Unrelated dirty packaging.json preserved.

All task checks have finished. Background jobs remaining: none. Latest make-third modules: Arm64FmovDispatch, X86ProducerPushExit, Arm64CiliumCallerSPWriterCall.
