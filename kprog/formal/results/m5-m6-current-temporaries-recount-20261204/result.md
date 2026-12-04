# formal81 result

568909f1b5df5cdbdc1b6c758850711e58c2a9f1 Bind Cilium halfword extension to current exported temporary
1099ebb6f2a2b126831475ca49ac6c3403c3d696 Bind Cilium next width call to current exported temporary
30f83d13df03831765b9a072d2d80d4b1760d5ac Mark CNT body input export noncomputable
6d5c2350400651ff4a61786d14758316662b0386 Mark UADDLV body input export noncomputable
68cb27cc22fe034867f2689ac18be29d113ca4c9 Bind MOV dispatch environments to current short-circuit temporaries
804180a5c8e9ca7d1a6d4fc3726a564a4d07bf49 Bind PUSH stack preparation reads to current exported temporaries
2f3988b5e4bed2124cf3b2b05bd18b105edc1c48 Bind Cilium writer prefix to current exported LR temporary
 
Production source delta: 0. Seven proof modules committed and pushed; 48 -> 48 theorem/lemma declarations; added or removed declarations 0.
All seven current-source focused Lean checks pass. verified-sources.json binds each passing command and retained log to its source SHA-256. No admission was added.
Application-named proof modules/declarations before -> after:
Cilium: 568/4717 -> 568/4717.
BCC: 0/0 -> 0/0.
Katran: 0/0 -> 0/0.
OTel: 0/0 -> 0/0.
Tetragon: 0/0 -> 0/0.
Tracee: 0/0 -> 0/0.
These are proof inventory counts. No new per-program checker load or timing run was performed; acceptance counts retain their recorded verdicts.

O1/O2/O4 scoped witnesses: 4/1/1 -> 4/1/1; current sources match all six retained witness hashes. New complete obligations: 0/0/0.
M6: all 662 retired manifest paths remain absent (233 old proof modules, 140 generated Lean contracts, 140 JSON contracts, 149 legacy generators/tools); additional removals 0. All 1240 recorded frozen files match; canonical C headers 140.
The existing retirement receipt and cleanup-log entries cover the removals; this session adds the current audit.

The predecessor formal79 pipeline is terminal: lake2 failed, witness-core passed, witness-sub failed because X86ProducerPushExitSource.olean is absent, make check failed in its lake build. predecessor-pipeline.json retains the exact command receipts and module failures. Neither whole-package lake build nor make check is claimed passed. Their current closure remains open.

Two inherited source-migration problems remain after the seven focused fixes:
1. Arm64CiliumCallerConfigHalfPre.lean still binds old statement s_trusted_arm64_arm64_sim_xdp_1510. The current label30 continuation is s_trusted_arm64_arm64_sim_xdp_1501 (Clight/Arm64CiliumCallerParts/Part034.lean, label30; body in Part008.lean). Rebinding alone passes the structural source decomposition but the execute theorem reaches a read from ___a64_tag_cells through ___a64_l_reg__207. Its sole clear-fault premise does not establish that read. The attempted source-binding migration is saved in half-pre-draft.patch and its failing current-source log is retained. The draft was removed from the shared source; there is no uncommitted proof edit.
2. X86ProducerPushExitSource.lean assumes X86ProducerPushRspSource.control consists only of enclosing loop frames. The current control starts with Kseq stackTail (returnControl ...); stackTail is another actual source loop containing stack storage. Its execution must be proved before composing the existing enclosing loop exits. Start from X86ProducerPushRspSource.lean, X86ProducerPushExitSource.lean, X86ProducerPushExit.lean and X86ProducerPushReturn.lean. The retained inherited failure reports Kseq rather than Kloop1.

Exact next step: migrate the current label30 pre-access execution proof using its actual caller storage representation, then migrate the PUSH stackTail/exit composition. Follow their current callers in Arm64CiliumCallerConfigHalfReadHead.lean, Arm64CiliumCallerConfigHalfReadSequence.lean and Arm64CiliumCallerConfigHalfSequence.lean. Compile each repaired module, then run the full lake build and make check to expose dependent source-binding failures; recount the complete obligations only after those checks close.
Do not replace these steps with new premises asserting the desired execution, new axioms, or omitted proof modules.

No background job remains from this session. The two initial task-owned lake build invocations were stopped before proof compilation to use focused current-source checks; their exit receipts are retained. No predecessor or unrelated process was stopped.
Raw commands, inspection sources, complete logs and monitoring receipts: /workspaces/kprog-raw/formal81/.
Receipt: kprog/formal/results/m5-m6-current-temporaries-recount-20261204/.

Snapshot UTC: 2026-12-04T09:32:35.830801+00:00
