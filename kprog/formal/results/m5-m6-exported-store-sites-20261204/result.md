# formal91 result

ce3c1fdfabba62e02d06978995d698bea887f40f Migrate MOV return cache lookup to the exported source temporary
7d0be6a0aec9f723e44ba9dcfa0f3a8b5ffeb22e Migrate return materialization lookup to the exported source temporary
b12fe66cd49f3346a6ce3f32e39d9132131ce987 Locate the original memset byte store in the exported handler
2e1d51e60225703e9f6d7841523e040bdc63931e Locate the original memset tag store in the exported handler
b8569a59e52e1afb06f166af1e78d06f250a287f Migrate memset byte lane to noncomputable exported identifiers
e40b980991f38776dc1ad66ac6cc1a0e83bc0562 Migrate MOV store-tag reads to exported temporary identifiers
615d71ded9566767a3c4d21be3bc739724c87d7d Migrate store-tag reads to exported temporary identifiers

Proof modules checked and pushed: 7; production delta 0; added admissions 0.
Changed-module declarations 104 -> 104.
Application proof inventory before -> after (modules/declarations): Cilium 568/4719 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; source hashes matching 6/6; new complete obligations 0/0/0.
M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.
lake-close: exit 1, 11.95 s.
make-close: exit 2, 0.51 s.
Remaining full-build modules: X86ProducerPushExit, Arm64CiliumCallerMOVMemoryWriterGuard, Arm64CiliumCallerMemoryWriterGuard, Arm64MemsetTagSource.
Blocker: make check cannot start its lookup-ambiguity check because cargo is absent from PATH. M5/M6 package closure remains open.
Next: Complete X86ProducerPushExit.from_cache by composing the pointer-slot loops and the original pointer and tag stores, then thread the changed heap, access equality and nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. The saved push-slot-composition-draft.lean is unverified: its five branch evaluations compile, but tail_skip_pointer_slots fails during simplification of the composed path. Migrate Arm64MemsetTagSource from the saved noncomputable draft (remaining goals at lines 121 and 157), then migrate Arm64CiliumCallerMOVMemoryWriterGuard:47 and Arm64CiliumCallerMemoryWriterGuard:46 using lake-close.log. Provide cargo on PATH for make check, whose check_lookup_ambiguity.py currently exits before lake build. Continue the dependency scan until lake build and make check pass.
Start files: kprog/formal/KProgFormal/ClightRefinement/{X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64MemsetTagSource,Arm64CiliumCallerMOVMemoryWriterGuard,Arm64CiliumCallerMemoryWriterGuard}.lean.
Raw logs and unverified drafts: /workspaces/kprog-raw/formal91. All jobs finished; no pending PIDs. Unrelated dirty packaging.json preserved.
