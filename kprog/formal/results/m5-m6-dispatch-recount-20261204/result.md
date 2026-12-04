# formal80 result

9deebad0bb5590191edcb785e1fe00604559d418 Migrate CNT path and dispatcher proofs to the current source body
5e0d13e90038e321bac0073fbf617beca21f0a18 Migrate ADD dispatch proofs to current short-circuit temporaries
b2b12d68206ed5643abf787d464849d7639efbe4 Migrate UADDLV composition and dispatcher to current reduction artifacts
a157577da7274f732c7b09bd86d1a43507fa39d7 Migrate UADDLV path proofs to noncomputable exports and current temporaries
4d6fb525c48731b350ed38a1aec9b61fe3ff24aa Migrate operand proof definitions to noncomputable Clight exports
8001e49c8b2e6befab2b26e44a9caa6fcc92b7dd Migrate MOV reader and SP alignment proofs to exported caller bindings
beb807717cc2e1ce14ecd0aeb049d7215b847228 Migrate MUL dispatcher proof to the current comparison temporaries
ccc6ec002da695da2b56daab5b38bb2e91ec2113 Migrate high reduction and CNT vector-store proofs to current exports
caabfcc3f25fe83ed9016bc7102338628f2902d1 Migrate PUSH RSP proofs to the actual two-part stack successor
bddab7ac21d62a9eedd9bf76ea744014c1353ec9 Migrate reduction call and reader proofs to current exported temporaries
01372c871c9b9b85fda9030bb402206bf839a783 Migrate Cilium halfword-copy and LINK proofs to current source parts

Production source delta: 0. Proof modules committed: 23; pending: 0.
The touched modules retain 157 -> 157 theorem/lemma declarations.
Application-named proof modules/declarations before -> after:
Cilium: 568/4717 -> 568/4717.
BCC: 0/0 -> 0/0.
Katran: 0/0 -> 0/0.
OTel: 0/0 -> 0/0.
Tetragon: 0/0 -> 0/0.
Tracee: 0/0 -> 0/0.
O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. New complete obligations: 0/0/0.
M6: all 662 manifest paths remain absent; additional removals 0; frozen files 1240, changed 0; canonical C headers 140.

All twelve inherited candidates are committed after focused source checks. The current temporary migration also covers ADD/MUL dispatch, CNT and UADDLV call/read/high/write/path/dispatch dependencies. The current Cilium halfword-copy and LINK source-part fixes pass focused checks. Every per-module verdict is retained with its source hash where recorded; driver exit 0 is not a statement that all inner checks passed.
The queued reductions9 check was stopped before compiler invocation; its driver exit -15 records that cancellation. reductions10 and reductions11 complete the final path and dispatcher source checks.
During this session kprog/formal/c/VerifierLoopShaping.h changed; retained generated Lean export hashes are unchanged. input-drift.json records this input change for the queued regeneration.
Whole-package lake build and make check closure remains open. The existing full build retains the two earlier Cilium source-binding failures; both have later focused successes at their fixed source. No new complete formal obligation is inferred from compilation.

Current full build progress: 1169/2425, KProgFormal.ClightRefinement.Arm64ProducerAbiRawSetup (12s).
Exact next step: preserve the existing lake2 -> witness-core -> witness-sub -> check2 pipeline. Consume its terminal logs, then fix the first remaining current-source failure. Start with /workspaces/kprog-raw/formal79/lake2.log, witness-core.log, witness-sub.log and check2.log; the source modules are under kprog/formal/KProgFormal/ClightRefinement/. The two currently recorded failing modules already have landed fixes; make check will rebuild them. Do not repeat the completed focused checks.
Active processes: full build PID 3576358 (wrapper 3576355, monitor 3576356); finite witness/check pipeline PID 3587131.
Expected pipeline finish: approximately 2026-12-04T09:30Z, a rough progress estimate; the remaining dependent modules can change it. Keep these existing processes.
No verifier loads or timing runs were performed. Verifier acceptance counts are unchanged by this proof-only task.
Receipt: kprog/formal/results/m5-m6-dispatch-recount-20261204/.
Raw commands and logs: /workspaces/kprog-raw/formal80/.
Snapshot UTC: 2026-12-04T06:50:36.968669+00:00
