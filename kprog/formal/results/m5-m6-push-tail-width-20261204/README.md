# formal88 result

4ae550417ded16885034a9437d29c829d9091061 Migrate Arm64ProgramEntryCntCall proof to current exported source
a0faf3129a93347d8be13648e04e2514f7ba999c Migrate Arm64FmovDestinationSite proof to current exported source
4f17c5a7cf28af525b47029388f06c7623c7b1c0 Migrate Arm64OrnRhsCall proof to current exported source
218516769aaa5d237ff394e79aa32ad3ad0e53ed Migrate Arm64CnegPath proof to current exported source
d672b7d1e86104a9ba7439cfdc86c44ddec254d9 Migrate Arm64SelectEqWrite proof to current exported source
691732e832401eaf434ff3c5f94588f62a93b277 Migrate Arm64CiliumCallerMOVContextGPR proof to current exported source
763f097b38d9401eadbdb0ed3f701fbcbb4da32b Migrate Arm64CiliumCallerWidthPrefix proof to current exported source
fcd3b4beadabf6064bdaa7fa86e9f04073e63bd1 Prove PUSH tail RSP reload, signed bound and width helper execution
5ea6717f99951b24e14eb0ec6017df8bfac14578 Migrate Arm64ProgramEntryUaddlvCall proof to current exported source
5c6782ff5e86b0e7bb0e13f838ecf296b724c2b1 Migrate Arm64OrnNumeric proof to current exported source
ea25f501f725808f0f60e324592eddec1b2a051d Migrate Arm64CnegDispatch proof to current exported source
a16cc88e7880f63c4844ff20213b8df544c0d4bf Migrate Arm64SelectDispatch proof to current exported source
1ddd80a7d33979db6d3b136f214b84f0eb2e98f7 Compose PUSH tail reload and width steps to actual pointer selection
b32732ea48ee67613787d34d172b6b26de8aac03 Migrate FMOV source pointer proof to current exported temporaries
e534ca6cab8a4329a730c1e34a1b7387c4fc4349 Migrate Arm64OrnPath proof to current exported source
f37d1120d020887facabe22f983c46bb4b55381f Migrate Arm64CnegBody proof to current exported source

All 15 changed modules pass focused Lean checks. Production delta 0; changed-module declarations 134 -> 141; no added admissions.
Application proof inventory before -> after: Cilium 568/4717 -> 568/4717; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0. These are module/declaration counts. No program generation, loads or timing runs.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; six witness source hashes match; additional complete obligations 0/0/0.
M6: 662 retired paths remain absent; 1240 frozen hashes match; 140 generated C headers retained; additional removals 0.

lake-full: exit 1, 400.71 s
make-full: exit 2, 165.02 s
lake-second: running or queued; PID 4098809
make-second: running or queued; PID None
Full-check logs contain earlier-source failures whose modules subsequently passed focused checks; the queued second checks cover the committed fixes. Full M5/M6 closure remains open.

Next: Continue X86ProducerPushExitSource.tailPointerChoice after tail_to_pointer: prove the source-3 pointer read, both shared-word and pointer stores, and thread their resulting memory and temporaries through X86ProducerPushExit.from_cache (its current unchanged-memory conclusion omits these effects). Then migrate Arm64CiliumCallerMOVPrefix.loop/parts from the actual label-c statement and Arm64CiliumCallerOperandGuard.parts from the actual WidthPrefix.next successor. Read the completed make-full, lake-second and make-second logs first, repair their remaining downstream modules (currently Arm64FmovReadOperands and Arm64OrnDispatch), and refresh this receipt.
Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExitSource.lean, X86ProducerPushExit.lean, Arm64CiliumCallerMOVPrefix.lean and Arm64CiliumCallerOperandGuard.lean. Raw logs and scripts: /workspaces/kprog-raw/formal88.
Background initial launcher PID 4089739; final-check launcher PID 4098531; expected finish 2026-12-04T12:55:18.740340+00:00. Child PIDs and current states: background-jobs.json. The final-check launcher waits for make-full.json, then runs lake-second and make-second sequentially. Log snapshots in this receipt are supplemented by the live PVC logs.
Unrelated dirty packaging.json preserved.
