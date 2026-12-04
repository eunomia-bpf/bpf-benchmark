# formal93 result

0e0a83b4390a13662a1b3788b465aea6088f4e8d Migrate memset byte gates to the current exported continuation
245a6dfcc7572f8cba8fc1273d7421b7801756cc Retain actual memset lane-selector temporaries in the result environment
64afa1f91bb6bde4871b11897193c315baff1873 Compose stack byte writes from the current memset tag continuation
0f0f4fbddba82de4f97478d60c93d068144905a6 Align physical memset correspondence with the reached tag-loop statement
07c5dfa282f7e7366f88739a4df5d4b019b12cfd Elaborate memset stack setup against the exported source constants
6052fb22f8dd68b7df191f1feb8225c6adfbd17c Migrate memset tag-table reads to the exported load temporaries
8ebb9138181119714a9a3a011de818f4bcf9f9ea Elaborate memset arm selection against the exported source constants
4468bfcf88d63a24b39e7f66d9c4cb926fc8efa2 Migrate memset ABI reads and the reached continuation to the current export

Proof modules checked and pushed: 8; production delta 0; added admissions 0.
Changed-module declarations 105 -> 105.
Application proof inventory before -> after (modules/declarations): Cilium 568/4719 -> 568/4719; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4 scoped witnesses 4/1/1 -> 4/1/1; matching source hashes 6/6; new complete obligations 0/0/0.
M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0.
select: exit 0, 2.07 s.
lake-fifth: exit 1, 9.41 s.
lake-seventh: exit 1, 7.72 s.
abi3: exit 0, 7.06 s.
tagread2: exit 0, 7.61 s.
lake-second: exit 1, 7.16 s.
make-final: exit 2, 5.54 s.
lake-sixth: exit 1, 4.9 s.
lake-fourth: exit 1, 31.33 s.
lake-first: exit 1, 4.98 s.
lane2: exit 0, 2.12 s.
lake-final: exit 1, 5.47 s.
abi2: exit 1, 8.11 s.
stack: exit 0, 4.33 s.
abi: exit 1, 7.58 s.
make-first: exit 2, 7.22 s.
physical: exit 0, 2.12 s.
setup: exit 0, 7.03 s.
lake-third: exit 1, 31.43 s.
tagread: exit 1, 7.61 s.
byte2: exit 1, 4.33 s.
byte3: exit 0, 3.22 s.
lane: exit 1, 2.12 s.
Remaining full-build modules: X86ProducerPushExit, Arm64MemsetAbiOriginal, Arm64CiliumCallerMemoryWriterUnmaterialize, Arm64CiliumCallerMOVMemoryWriterUnmaterialize.
Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset CPUs 16-19. Cargo lookup command exits 0 with 0 tests and 24 filtered out.
Next: Compose X86ProducerPushExitSource.tail_prefix, tail_tag_execute, tail_tag_scalar, tail_to_pointer, tail_pointer_select and tail_skip_pointer_slots in X86ProducerPushExit.from_cache; execute slot 5 pointer/tag stores with tail_pointer_write_execute and tail_tag_body_execute; thread the changed heap/access/nextblock through X86ProducerPushDeallocate and X86ProducerPushReturn. Migrate both Cilium MemoryWriterUnmaterialize modules: Word.after now starts with a tag-preparation sequence; the guarded remainder is its second child; extract the payload loop from that guard rather than old numbered statement 76. The non-MOV path uses t176 for the pointer guard and t14151 for the numeric-return cache. Keep the new tag-preparation assignments in execution and resultEnv. First migrate Arm64MemsetAbiOriginal.lean: its line 13 temps depends on exported noncomputable definitions; migrate its old ABI continuation to s_kprog_arm64_program_memset_115 and continue the dependency scan. The latest full checks report this module plus PUSH and both Cilium modules.
Start files: kprog/formal/KProgFormal/ClightRefinement/{X86ProducerPushExitSource,X86ProducerPushExit,X86ProducerPushDeallocate,X86ProducerPushReturn,Arm64MemsetAbiOriginal,Arm64MemsetStoreRoute,Arm64CiliumCallerMemoryWriterUnmaterialize,Arm64CiliumCallerMOVMemoryWriterUnmaterialize}.lean.
Raw logs: /workspaces/kprog-raw/formal93. No pending jobs. Unrelated dirty files preserved. M5/M6 full-package closure remains open.
