# formal96 result

097e76006ed21e10c3b76f78ca92cbb52e37eb9d Migrate stack-base backedge proof to exported temporary reads
674a947d45291477e63fa8ee4058aa73b44e9934 Compose exported PUSH tail entry and scalar tag normalization
e8f25c093646456ddf2437c20d51e30c60998a7b Mark memset iteration resource proofs noncomputable
4b728e74d1b4e1bb443f7dc88e31c576cb33585c Mark memset iteration advance proofs noncomputable
ead0ac1d1b8df8774cfd029ec3252d3ddcc2fef9 Align memset iteration entry with exported ABI temporaries
713fe4f101200a40e83d449f4320a633e4e087ad Mark memset write-loop proofs noncomputable
cdf4de93e68b027800597b52f95ecc1681692148 Align memset tag transfer with exported call and bias temporaries
d72313ad869558858501f27ed1aa5d63ac6d69bd Align memset tag-loop selector with the exported branches

Eight proof modules checked and pushed; production delta 0; added admissions 0. Changed-module theorem/lemma declarations 113 -> 114. The added theorem tail_scalar_prefix composes 47 real exported PUSH tail steps through scalar tag normalization and preserves the complete heap. The initial stack-base-backedge module and six further memset modules compile.
Application proof inventory before -> after (modules/declarations): Cilium 568/4719 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No program generation, checker loads or timing runs.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; matching witness hashes 6/6; new complete obligations 0/0/0. M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.
Final lake build exits 1 (21.792 s); make check exits 2. Full-package M5/M6 closure remains open.

Next: migrate Arm64MemsetTagTransferStore.lean from the current exported branch instead of the old numbered statement; its first failure is at line 40, original transfer-store extraction, followed by source equality failures at line 102. Arm64MemsetTagTransferLoop now extracts alignedSet and storeBranch from the actual guards and uses t81. Arm64MemsetTagTransfer now uses t82, t70 and t95. Continue the full dependency scan after the store module passes.
PUSH: compose X86ProducerPushExitSource.tail_scalar_prefix with tail_to_pointer and tail_pointer_select in X86ProducerPushExit.from_cache, then execute slot-5 pointer/tag stores with tail_pointer_write_execute and tail_tag_body_execute. Thread the resulting heap, access and nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. The old from_cache still composes directly from the stack-loop exit to enclosing-loop exits at line 57.
Cilium: migrate both Arm64CiliumCaller{,MOV}MemoryWriterUnmaterialize.lean entry extractions. Retain new tag preparation before the guarded remainder, extract its true payload from that guard, update non-MOV t176/t14151, and retain preparation assignments in resultEnv. Read-only inspection of the non-MOV stage found Seq(preparation, Seq(dummy, Seq(guarded,tags))); its preparation selects on store_tag == 0 and writes stw_tag from t173. The old hardcoded numbered statement _76 now denotes a call, so derive the payload from the current guard rather than that name.
Start files: kprog/formal/KProgFormal/ClightRefinement/{Arm64MemsetTagTransferStore,Arm64MemsetTagTransferLoop,Arm64MemsetTagTransfer,X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64CiliumCallerMemoryWriterUnmaterialize,Arm64CiliumCallerMOVMemoryWriterUnmaterialize}.lean.
Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset CPUs 16-19.
Receipts: kprog/formal/results/m5-m6-stack-base-backedge-20261204/. Raw logs and reproduction scripts: /workspaces/kprog-raw/formal96/. No pending jobs. Unrelated dirty files preserved.
