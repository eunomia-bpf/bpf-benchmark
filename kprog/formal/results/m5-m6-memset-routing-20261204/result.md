# formal94 result

28c2888d5f2d16082699b4397f232f98cf48e736 Migrate the original memset ABI proof to the exported continuation
188330a91004b4cb7faa0f1de49a5a1cc5133435 Migrate memset stack routing to current exported ABI and SP temporaries
75a1941cd2ce8f21dc4a4ee644ab31782d6403e2 Migrate memset pointer routing to the exported read sequence
e6b40583d94ffe3a26a1412558ccd69bdb9313f5 Migrate memset stack-action proof to the exported width-selection statement
568eadd1b0d55a291b3dc5be98650fc18693f513 Migrate memset loss setup to the current exported ABI environment

Proof modules checked and pushed: 5; production delta 0; added admissions 0.
Changed-module declarations 51 -> 51.
Application proof inventory before -> after (modules/declarations): Cilium 568/4719 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; matching source hashes 6/6; new complete obligations 0/0/0.
M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.
loss: exit 1, 4.34 s.
lake-second: exit 1, 23.12 s.
make-final: exit 2, 10.09 s.
inspect2: exit 0, 1.58 s.
lake-first: exit 1, 19.35 s.
inspect3: exit 0, 1.59 s.
lake-final: exit 1, 9.68 s.
inspect: exit 0, 1.58 s.
abi2: exit 0, 2.63 s.
stack: exit 1, 9.27 s.
loss2: exit 0, 3.21 s.
action: exit 0, 3.23 s.
pointer: exit 1, 15.41 s.
pointer4: exit 0, 14.83 s.
stack3: exit 0, 7.66 s.
pointer2: exit 1, 15.44 s.
lake-final2: exit 1, 16.78 s.
make-final2: exit 2, 16.82 s.
inspect4: exit 0, 1.58 s.
pointer3: exit 1, 15.38 s.
inspect5: exit 0, 1.58 s.
stack2: exit 1, 9.32 s.
Remaining full-build modules: X86ProducerPushExit, Arm64CiliumCallerMemoryWriterUnmaterialize, Arm64CiliumCallerMOVMemoryWriterUnmaterialize, Arm64MemsetStoreRoute.
Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset CPUs 16-19. Cargo lookup command exits 0 with 0 tests and 24 filtered out.
Next: Start with the remaining Arm64MemsetStoreRoute migration reported by the final dependency scan; use Arm64MemsetLossSetup.store and the current exported Clight statement rather than old numbered statements. Continue the full dependency scan after it compiles. Compose X86ProducerPushExitSource.tail_prefix, tail_tag_execute, tail_tag_scalar, tail_to_pointer, tail_pointer_select and tail_skip_pointer_slots in X86ProducerPushExit.from_cache, execute slot 5 pointer/tag stores with tail_pointer_write_execute and tail_tag_body_execute, and thread changed heap/access/nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. Migrate both Cilium MemoryWriterUnmaterialize modules: retain the new tag-preparation sequence before the guarded remainder, extract the payload from its guard, use t176 and t14151 on the non-MOV path, and retain new assignments in resultEnv. Then rerun lake build and make check.
Start files: kprog/formal/KProgFormal/ClightRefinement/{Arm64MemsetLossSetup,Arm64MemsetStoreRoute,X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64CiliumCallerMemoryWriterUnmaterialize,Arm64CiliumCallerMOVMemoryWriterUnmaterialize}.lean.
Raw logs: /workspaces/kprog-raw/formal94. No pending jobs. Unrelated dirty files preserved. M5/M6 full-package closure remains open.
