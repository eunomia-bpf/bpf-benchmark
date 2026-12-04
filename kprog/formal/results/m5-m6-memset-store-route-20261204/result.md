# formal95 result

ce8ef45e8a6885195d31d391e1746d7aa0812847 Migrate memset store routing to the exported guard branch
8edc3879096c44f43b1f50d6b9785c09f897d713 Mark memset store execution proofs noncomputable
5a0f81fd30d9fde8714ac63fb765b421c705138e Migrate memset store backedge to the current exported statements

Proof modules checked and pushed: 3; production delta 0; added admissions 0.
Changed-module declarations 37 -> 37.
Application proof inventory before -> after (modules/declarations): Cilium 568/4719 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; matching source hashes 6/6; new complete obligations 0/0/0.
M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.
make-final: exit 2, 6.04 s.
backedge: exit 1, 9.41 s.
make-end: exit 2, 11.35 s.
lake-final: exit 1, 11.16 s.
backedge2: exit 0, 8.84 s.
lake-end: exit 1, 11.47 s.
execution: exit 0, 3.23 s.
make-final2: exit 2, 11.14 s.
Remaining full-build modules: X86ProducerPushExit, Arm64CiliumCallerMemoryWriterUnmaterialize, Arm64CiliumCallerMOVMemoryWriterUnmaterialize, Arm64MemsetStackBaseBackedge.
Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset CPUs 16-19. This session ran no program generation, checker loads or timing runs.
Next: Migrate Arm64MemsetStackBaseBackedge next: add the noncomputable section and align any old statement numbers and temporary reads with the current export. Arm64MemsetStoreRoute, Arm64MemsetStoreExecution and Arm64MemsetStoreBackedge now compile. Continue the full dependency scan. Compose X86ProducerPushExitSource.tail_prefix, tail_tag_execute, tail_tag_scalar, tail_to_pointer, tail_pointer_select and tail_skip_pointer_slots in X86ProducerPushExit.from_cache; execute slot 5 pointer/tag stores with tail_pointer_write_execute and tail_tag_body_execute, and thread changed heap/access/nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. Migrate both Cilium MemoryWriterUnmaterialize modules: retain the new tag-preparation sequence before the guarded remainder, extract the payload from its guard, use t176 and t14151 on the non-MOV path, and retain new assignments in resultEnv. Then rerun lake build and make check. M6 has no additional removals in this session.
Start files: kprog/formal/KProgFormal/ClightRefinement/{Arm64MemsetStackBaseBackedge,Arm64MemsetStoreBackedge,Arm64MemsetLossSetup,Arm64MemsetStoreRoute,Arm64MemsetStoreExecution,X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64CiliumCallerMemoryWriterUnmaterialize,Arm64CiliumCallerMOVMemoryWriterUnmaterialize}.lean.
Raw logs: /workspaces/kprog-raw/formal95. No pending jobs. Unrelated dirty files preserved. M5/M6 full-package closure remains open.
