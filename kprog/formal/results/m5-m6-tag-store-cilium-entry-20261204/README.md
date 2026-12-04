# formal97 result

18ea42918c0aed5e7ce8c59f1efaedb76e5c13ac Migrate memset tag-store proof to the exported guarded branch
b6334eca270607be1cfabd1553aae3519f5a88d0 Mark memset transfer-completion environments noncomputable
fd8ea9af6cea8b5e04aebf5d53d959e4e359544f Mark memset clobber-entry proofs noncomputable
e99d840c22581539ade5c7ad6a93413fc08c655a Migrate Cilium word unmaterialization through tag preparation
47b42aeef8eb8f8ac444ecd5908da1ad5cb22f53 Migrate Cilium MOV unmaterialization through tag preparation
156847b8bce2514456c79e22527a6276c4d92b81 Mark memset release-loop proof environments noncomputable
b8e63c392d62f17482af6998981d0472ef3ffefb Preserve payload index across Cilium tag preparation
23e499bad201dcf3a2cfa1e89240f0bd770ce72f Mark memset release-store proof definitions noncomputable
76a528b5ccc6a8655db66cd893116d667fc482cb Migrate Cilium tag-store proof to its exported loop body
334fc9747b4a8e760dbc10f5c94354a1f8eb453b Mark memset release-completion environments noncomputable
a41c136a0711515d459beb9339402c4f71529b46 Compose Cilium tag loop with its prepared tag value
ba192ac84ebf87bfec7454176ba71d628a00552c Mark memset release-tag loop proofs noncomputable
9bd9f36882027d82acd83612ed397ba03f30308e Migrate Cilium writer tail to the exported loss check
cd6f6be86e887dd8c7b9542cb01a4b897f3d488e Mark memset release-tag store proofs noncomputable
75db7b4a11a53f5b0cc640ad365f3dacf53c4918 Preserve MOV payload index across tag preparation
2cb5ab0e821cb93beab4b25a8c33e0347da4b518 Migrate Cilium postindex proof to the exported temporary

Seventeen proof modules checked and pushed; production delta 0; added admissions 0. Changed-module theorem/lemma declarations 369 -> 375. Both Cilium entry proofs retain the seven tag-preparation steps, all temporary writes and the complete word heap. Their RETURN route is 45 steps; the ordinary composed route is 174 steps and the MOV mask route is 79 steps. The tag store and loop use prepared stw_tag and the current exported source.

Application proof inventory before -> after (modules/declarations): Cilium 568/4719 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No program generation, checker loads or timing runs.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; witness hashes matching 6/6; new complete obligations 0/0/0. M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.
Final lake build exits 1 (6.458 s); make check exits 2 (6.612 s), at source 2cb5ab0e821cb93beab4b25a8c33e0347da4b518. Full-package M5/M6 closure remains open.

Next step: migrate Arm64MemsetReleaseTagComplete.lean definitions at lines 36 and 45 into a noncomputable section, then continue the full dependency scan. Arm64MemsetReleaseTagStore now compiles, including its store/frame proofs.
Cilium MOV: migrate Arm64CiliumCallerMOVMemoryWriterTag.lean at line 21, using the now-checked Arm64CiliumCallerMemoryWriterTag.lean as the source-shape model. Extract the shifted body from MOVMemoryWriterUnmaterialize.tags, use prepared stw_tag, current load temporary 177 and the exported nonvolatile pointer type. Then migrate its loop/tail dependencies as the scan exposes them.
Cilium ordinary: migrate Arm64CiliumCallerStoreSuccessor.lean line 20 to the actual exported successor. Arm64CiliumCallerMemoryWriterTail and Arm64CiliumCallerPostindex now compile; Postindex uses temporary 212 and Tail uses 14147 and the current break 137.
PUSH remains at X86ProducerPushExit.lean:57. Compose tail_scalar_prefix with tail_to_pointer, tail_pointer_select and tail_skip_pointer_slots from X86ProducerPushExitSource.lean. Execute slot-5 pointer/tag stores with tail_pointer_write_execute and tail_tag_body_execute. Thread their resulting heap/access/nextblock through X86ProducerPushDeallocate.lean and X86ProducerPushReturn.lean. The old from_cache still composes directly from the stack-loop exit to enclosing-loop exits.

Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset CPUs 16-19. The two Cilium entry proofs use maxRecDepth 2048 locally for the 45-step simplification.
Receipts: kprog/formal/results/m5-m6-tag-store-cilium-entry-20261204/. Raw logs and reproduction scripts: /workspaces/kprog-raw/formal97/. No pending jobs. Unrelated packaging.json modification preserved.
