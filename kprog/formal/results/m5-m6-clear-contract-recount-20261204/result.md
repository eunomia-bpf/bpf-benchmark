# formal78 result

7fd7f3f62b0e57c990c880ff9a5cf7e1839d6377 Migrate arm64 caller continuations and producer proof metadata
82cbef8fe7c885ddf6061c3380cc2395933a0389 Migrate MOV, CNT and producer metadata proof consumers
a7a250d0a829bc25ff450e16df351cef7d8a381c Migrate caller configuration and scalar-entry continuations
8dc820286924d7976bfbbe5eaecafa50bf83b45e Migrate call-frame clearing proofs to ordinary tag-word accesses
39bcd1d48ad418127e210b306549454324009e55 Migrate scalar writer and byte-release proof consumers
92f8776cb8e0c942a85d42bde247d7a246e3ac34 Complete ordinary tag-word initialization and downstream reduction migrations
3631037ace48f4e185354f8f1ed10743bf768aef Migrate pointer, condition and producer allocation proofs to current exports

Production source delta: 0. Changed proof modules: 40; committed: 35; uncommitted candidates: 5.
The changed modules contain 355 -> 354 theorem/lemma declarations. The superseded separate copyWord_step is removed because the current eight-command clear loop loads directly into its working word.
Application-named proof source modules/declarations before -> after:
Cilium: 568/4717 -> 568/4717.
BCC: 0/0 -> 0/0.
Katran: 0/0 -> 0/0.
OTel: 0/0 -> 0/0.
Tetragon: 0/0 -> 0/0.
Tracee: 0/0 -> 0/0.
O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. New complete obligations: 0/0/0.
M6: all 662 retired manifest paths remain absent; additional removals 0. Frozen files: 1240; changed: 0. Canonical C headers: 140.
lake: exit 1; 681.71 s; peak PSS 7815912 KiB; memory cutoff False.
lake2: exit 1; 460.55 s; peak PSS 7418528 KiB; memory cutoff False.
lake3: exit 1; 700.84 s; peak PSS 4884536 KiB; memory cutoff False.
lake4: exit 1; 316.02 s; peak PSS 7856324 KiB; memory cutoff False.
final-focused: exit 0; 20.77 s; peak PSS 3966110 KiB; memory cutoff False.
witnesses: exit 1; 1.03 s; peak PSS 866090 KiB; memory cutoff False.
check: exit 2; 177.78 s; peak PSS 7851364 KiB; memory cutoff False.
The initial public query stopped on the missing X86ProducerGhostStore.olean. The subsequent focused build of that module and MOVK/CNT/UADDLV consumers passes. The queued witnesses2 query records the next current-library verdict.
Whole-package lake build and make check closure remains open at this snapshot.
Exact next step: consume the existing finite pipeline (lake5, witnesses2, check2), inspect only the failing modules in its logs, and finish their current-source proof migrations. The current lake5 scan reaches Arm64CntHigh.lean, Arm64UaddlvHigh.lean and Arm64CntVectorWrite.lean. Start from their first errors in lake5.log: metadata remains noncomputable and reduction temporaries still use prior source identifiers. Preserve the now-passing direct store proof. WidthPrefix.lean has the actual exported 149/150 candidate; its observed verdict and the caller linked-continuation candidates are in proof-migration.json and uncommitted-proof-diff.patch.
Uncommitted candidates: Arm64CiliumCallerLinkedABIBase.lean, Arm64CiliumCallerLinkedHelperEntry.lean, Arm64CiliumCallerLinkedHelperSetup.lean, Arm64CiliumCallerLinkedStackHelperEntry.lean, Arm64CiliumCallerWidthPrefix.lean.
Active finite commands: lake5 PID 3536723; finite pipeline: lake5 -> witnesses2 -> check2 PID 3536709.
Expected pipeline finish (estimate): 2026-12-04T05:14:14.886736+00:00. Keep these existing processes; the pipeline runs the two subsequent checks itself.
No verifier loads or timing runs were performed.
Receipt: kprog/formal/results/m5-m6-clear-contract-recount-20261204/.
Snapshot UTC: 2026-12-04T04:54:14.886736+00:00
