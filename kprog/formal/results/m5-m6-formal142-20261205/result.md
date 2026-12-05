Memcpy transfer proof migration through Sequential: 14 modules checked, committed and pushed.
daeedb521dae Migrate exported memcpy transfer loop to aligned advancement
0c1a0f404557 Select exported memcpy copy-tag case from the loop body
ab05f021c710 Migrate memcpy source stack-pointer proof to exported temporaries
b1eb4b647720 Migrate exported memcpy copyprefix proof
7f90ca98c3cd Migrate exported memcpy destinationsp proof
b2a4ffe3f05c Migrate exported memcpy copygates proof
99f4bc90870f Migrate exported memcpy guardprefix proof
962a71a4b8f8 Migrate exported memcpy sourceaddress proof
cfe979a6f970 Migrate exported memcpy sourceprefix proof
78a29e1eff17 Migrate memcpy source tag proof to exported memory read
0bbb1c5b287e Migrate exported memcpy tagstore proof
fa1ce1b5fb29 Migrate exported memcpy activebody proof
8fd032f5c97c Prove the exported memcpy aligned iteration and early exit
b6f72784bf1f Compose the exported memcpy aligned transfer iterations
Proof changes only; runtime changes 0; new admissions 0; generated B 0; checker loads 0.
Application inventory (modules/theorems), before -> after: Cilium 568/4731 -> 568/4731; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
O1/O2/O4 scoped witnesses: 4/1/1 -> 4/1/1. M6: 662 retired paths absent; 1240 frozen files unchanged.
Successful checks: inherited Loop, CopyTag, SourceSP, CopyPrefix, DestinationSP, CopyGates, GuardPrefix, SourceAddress, SourcePrefix, SourceTag, TagStore, ActiveBody, Iteration and Sequential.
Next step: read closure.rc and closure.log; fix the first failing module if any. The running driver starts the full Lake build after closure passes, then make check after the full build passes.
Background: PID 236093; /workspaces/kprog-raw/formal142/{closure,full,check}.log and matching .rc files; expected finish around 2026-12-05T21:35Z.
Blockers: none in the checked memcpy modules; closure and full confirmation remain in progress.
Receipt: kprog/formal/results/m5-m6-formal142-20261205/.
