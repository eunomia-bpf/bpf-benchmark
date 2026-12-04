# formal92 result

0c7f645d9ba5ea2604dcecf851384c18627ab4fc Migrate memset tag source to the exported header temporary
fc59176521a36d79b8eff96594894294d703ed68 Migrate memory writer guard to exported identifiers and loop
ea2c34f895bfd9a6a5521aa34c48333c7b7bc8e3 Migrate MOV memory writer guard to exported identifiers and loop
6a2683d6c1117e4f4d74ea7da220f1bb9465798a Compose the original PUSH pointer-slot false branches
22d33580ad03c6c49b7651505f29d649eb2cd147 Migrate memory writer SP loop to the exported source
77c53f4e41d30b28c93bde88a54aa1a374c98a81 Migrate MOV memory writer SP loop to the exported source
47ac5fd2898a7656ec23b0a47adf4d685f545a0f Migrate memory writer address loop and preindex temporary
a9828d98155e3a0dfe7843e9050ecb1203c9cd3c Migrate MOV memory writer address loop to the exported source

Proof modules checked and pushed: 8; production delta 0; added admissions 0.
Changed-module declarations 133 -> 135.
Application proof inventory before -> after (modules/declarations): Cilium 568/4719 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; matching source hashes 6/6; new complete obligations 0/0/0.
M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.
make-final: exit 2, 35.19 s.
make-close: exit 2, 0.5 s.
lake-final: exit 1, 6.61 s.
make-toolchain: exit 2, 31.21 s.
lake-close: exit 1, 9.46 s.
Remaining full-build modules: X86ProducerPushExit, Arm64MemsetByteGates, Arm64CiliumCallerMemoryWriterUnmaterialize, Arm64CiliumCallerMOVMemoryWriterUnmaterialize.
Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset CPUs 16-19. Cargo lookup command exits 0 with 0 tests and 24 filtered out.
Next: Compose the proved tail_prefix, tail_tag_execute, tail_tag_scalar, tail_to_pointer, tail_pointer_select and tail_skip_pointer_slots in X86ProducerPushExit.from_cache. Execute slot 5 pointer/tag stores using tail_pointer_write_execute and tail_tag_body_execute. Thread the resulting heap, access equality and nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. Migrate Arm64MemsetByteGates from the old numbered statement to the actual tag-loop continuation, and both Arm64CiliumCallerMemoryWriterUnmaterialize and Arm64CiliumCallerMOVMemoryWriterUnmaterialize to the current exported loop. Continue the full dependency scan.
Start files: kprog/formal/KProgFormal/ClightRefinement/{X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64MemsetByteGates,Arm64CiliumCallerMemoryWriterUnmaterialize,Arm64CiliumCallerMOVMemoryWriterUnmaterialize}.lean.
Raw logs: /workspaces/kprog-raw/formal92. No pending jobs. Unrelated dirty files preserved. M5/M6 full-package closure remains open.
