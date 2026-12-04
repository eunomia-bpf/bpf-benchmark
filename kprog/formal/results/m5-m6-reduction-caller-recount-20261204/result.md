# formal79 result

9038bd30386394f990255a00814043dc451dd8cc Migrate UADDLV vector-write proofs to current reduction temporaries
2816b6fc982d23a521f3f42166d8c1c8c9a483d1 Migrate caller continuations and inline MOV source bindings
ce1460a9f173d59fb3c9fd8fe2185ed19a68712c Migrate high reduction and vector-store proofs to current exports
ac282bf188b1598f070c0cb9c435029ed7880d56 Migrate reduction composition, ADD dispatch and operand-guard continuations
1d5b3ca080901726f4c2cb5bb7c1594ff5b6ef09 Migrate producer temporary chunks and PUSH local allocation proofs
96108203d8b69096e14547e21ebc2966e9d8cfa3 Migrate scalar proof definitions to noncomputable exports

Production source delta: 0. Proof modules touched: 30; committed: 18; candidates: 12.
The touched modules retain 207 -> 207 theorem/lemma declarations.
Application-named source modules/declarations before -> after:
Cilium: 568/4717 -> 568/4717.
BCC: 0/0 -> 0/0.
Katran: 0/0 -> 0/0.
OTel: 0/0 -> 0/0.
Tetragon: 0/0 -> 0/0.
Tracee: 0/0 -> 0/0.
O1/O2/O4 retained scoped witnesses: 4/1/1 -> 4/1/1. New complete obligations: 0/0/0.
M6: all 662 manifest paths remain absent; additional removals 0; frozen files 1240, changed 0; canonical C headers 140.
lake: exit 1; 244.48 s; peak PSS 7870984 KiB; memory cutoff False; head 2816b6fc982d23a521f3f42166d8c1c8c9a483d1.
reductions: exit 0; 13.64 s; peak PSS 2289942 KiB; memory cutoff False; head 55bc38d885e4886b2f37e2e9e3cc84048c07000e.
witnesses: exit 1; 1.61 s; peak PSS 831447 KiB; memory cutoff False; head 2816b6fc982d23a521f3f42166d8c1c8c9a483d1.
scalar: exit 0; 7.64 s; peak PSS 2545919 KiB; memory cutoff False; head ce1460a9f173d59fb3c9fd8fe2185ed19a68712c.
caller-producer: exit 1; 161.67 s; peak PSS 7852186 KiB; memory cutoff False; head 54a1460a205c2867860ed38dd869ffb4168b78a0.
check: exit 2; 126.11 s; peak PSS 7874585 KiB; memory cutoff False; head 0a8a2de82dd8a611dbafece6fdddde0a53c17592.

The formal78 predecessor pipeline reached terminal states: lake5 exit 1, witnesses2 exit 1, check2 exit 2. Their final receipts and logs are retained in predecessor-checks.json and predecessor-*.log.gz.
The three named high-reduction/vector-store modules pass the reductions focused check. The scalar entries and ADD proof pass the scalar check. SUB temporary metadata and all five PUSH locals pass their reached module builds. All five inherited caller candidates are committed.
The PUSH RSP candidate follows the actual two-part successor, retains its second part in the continuation and counts the additional sequencing transition. Its current-source verdict remains in the full pipeline.
During this session shared arm64 source commits changed 84 of 398 retained generated Lean exports. The source-input and generated-export hash manifests record both states. The new full build reached Arm64NopDeclarations and passed it; its subsequent current-export verdict is recorded in the active log or terminal lake2 receipt. These Lean exports are ignored build products.
Whole-package lake build and make check closure remains open at this snapshot.
Exact next step: consume the existing lake2 -> witness-core -> witness-sub -> check2 pipeline. Read first errors in /workspaces/kprog-raw/formal79/lake2.log and check2.log, then migrate only those current-source proof consumers. The current source binding files and every pending candidate are listed below and in proof-migration.json; uncommitted-proof-diff.patch preserves their exact edits.
Candidate files: Arm64AddImmediateOperands.lean, Arm64AddRegisterOperands.lean, Arm64CiliumCallerMOVReaders.lean, Arm64CiliumCallerSPAlignment.lean, Arm64CntDispatch.lean, Arm64MulDispatch.lean, Arm64UaddlvPath.lean, X86ProducerPushRspAddress.lean, X86ProducerPushRspExecute.lean, X86ProducerPushRspRead.lean, X86ProducerPushRspSource.lean, X86ProducerPushRspValue.lean.
Current reached failures:
No new refusal has been emitted by the current full build at this snapshot.
Active processes:
lake2: PID 3576358.
finite witness/check2 pipeline: PID 3587131.
Estimated pipeline finish: 2026-12-04T06:29:44.181324+00:00 (estimate). Preserve these existing processes.
No verifier loads or timing runs were performed.
Receipt: kprog/formal/results/m5-m6-reduction-caller-recount-20261204/.
Snapshot UTC: 2026-12-04T05:54:44.181324+00:00
