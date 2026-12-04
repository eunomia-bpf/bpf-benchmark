# formal85 result

253939e1fc972808ca3f2188317f5181c0a3af4e Mark Arm64ModifiedRead proof environments noncomputable
fcf98ef7f7723f85b32cc8578a430388d45f4156 Mark Arm64AddImmediateCallRights proof environments noncomputable
1385da85cddd9f2ad4f0b1c4e72b820c465cb7ad Mark Arm64AddImmediateCall proof environments noncomputable
359a12f398e1309abf96d04d9c57ab4567c75f59 Bind Arm64CiliumCallerExit composition to current exported source
1fe401a5bb482010fc8be7fc32aa2d47c4829c76 Bind Arm64CiliumCallerConfigNextLabel composition to current exported source
e3301a74cde47d3f502d80b5fe690b6882a8dd94 Migrate PUSH metadata clearing to eight-command shared-word source
1566d5a2e35b6d45f764212e0556551d7d3f7bdc Migrate Arm64ModifiedPrefix proof environment to current source
a810513ff0ef11eb190f6ff887930a1ab02fe03e Migrate Arm64ProgramEntryAddRegisterCall proof environment to current source
d1049853ab1906b4029f621cb6ba1258b6a108d8 Migrate X86ProducerPushStorageSetup proof environment to current source
7912a00351841de6ed479d0fbad8272dc960fcd3 Bind caller initializer sequence to current exported source
c09f4b1adac884efc5d857b5ee147e0255a2a14f Migrate Arm64ModifiedModifier proof to current exported source
17b64e1993fd29e2048c478e0c7d27b4b25e5f74 Migrate Arm64ProgramEntryMulCall proof to current exported source
0bbed94663a0feea656625965f0221aa7a5badcf Migrate X86ProducerPushStorageSelect proof to current exported source
5ffc71eaed7e819e21b9e1f93b8c8028b2074139 Migrate Arm64CiliumCallerDefaults proof to current exported source
ac4defc9d966bb7fc4269e75f069b0641f3e8d5d Migrate Arm64ModifiedCall proof to current exported source
a97e66fd28e6b527bb6a2d641156930d2c03abe6 Migrate Arm64ProgramEntryCompareCall proof to current exported source
22cf23138c5e5e3b03a2864ef2ef83baa571bf84 Migrate X86ProducerPushCacheExecute proof to current exported source

Seventeen proof modules passed focused checks and were committed/pushed; production source delta 0. Changed declarations 161 -> 161 (see verified-sources.json for the computed inventory). No admissions added.

Application-named proof inventory before -> after: Cilium 568 modules / 4717 declarations -> 568 / 4717; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. No per-program loads or timing runs.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; six source hashes match; new complete obligations 0/0/0.
M6 audit: 662 retired manifest paths absent, 1240 frozen hashes match, 140 canonical C headers retained; additional removals 0.

Latest completed full checks at 7912a00351841de6ed479d0fbad8272dc960fcd3: lake-second exit 1 (198.24 s), make-second exit 2 (22.42 s). Their four environment/source-binding failures have subsequent focused passing repairs; PUSH tail remains open.
Exact next step: execute and prove X86ProducerPushRspSource.stackTail, then compose its Kseq continuation before X86ProducerPushExitSource enumerates enclosing loop exits. Start from KProgFormal/ClightRefinement/X86ProducerPushRspSource.lean, X86ProducerPushExitSource.lean:14 and X86ProducerPushExit.lean:38. Retained structural excerpt: ../m5-m6-cmp-gates-clear-source-20261204/stack-tail-source.txt.gz. It contains 27 temporary assignments, two helper calls and three stores; the old loop-only exit does not cover those effects.
First poll current checks using /workspaces/kprog-raw/formal85/{lake-current,make-current}.{pid,json,log}; launcher PID 4023625. Expected finish about 2026-12-04 11:34 UTC; follow background-jobs.json for snapshot status. Continue new errors from terminal-errors.json / current logs, then run a complete build/check on the final committed source.
Receipt: kprog/formal/results/m5-m6-push-word-caller-compose-20261204. Raw logs: /workspaces/kprog-raw/formal85. Source head: 22cf23138c5e5e3b03a2864ef2ef83baa571bf84.
Unrelated kprog/formal/results/m5-cilium-caller-export/packaging.json preserved.
