# formal98 result

Twenty-six proof modules checked and pushed in 27 commits. Production delta 0 lines; proof delta +207/-84; changed-module declarations 227 -> 229; added admissions 0. The ReleaseTagComplete, MOV tag/store successor chain and reached memset chain compile. The MOV suffix composes all 174 original steps with the prepared stw_tag. The checked PUSH tail_scalar_to_slot composes 115 original transitions through slot selection; execute_at derives local deallocation from the current reached heap and its access invariant.

Application proof inventory before -> after (modules/declarations): Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No program generation, checker loads or timing runs.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; hashes matching 6/6; new complete obligations 0/0/0. M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0. Existing retirement entries remain in kprog/docs/cleanup-log.md.
Final lake build exits 1; make check exits 2. Their remaining modules are X86ProducerPushExit.lean:57 and Arm64MemcpyStackSetup.lean:65. Whole-package M5/M6 closure remains open.

Exact next step:
1. Start at kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyStackSetup.lean:65. Migrate its exported-identifier-dependent definitions into a noncomputable section, build that module, then continue the dependency scan. The retained error group has 101 diagnostics beginning at definition offsetValue; see full18.log.gz and make-end.log.gz.
2. Start at X86ProducerPushExit.lean:40. Use X86ProducerPushExitSource.tail_scalar_to_slot to reach tailSlotFive with the real post-cache heap; execute slot-5 pointer and tag bodies using tail_pointer_write_execute and tail_tag_body_execute; carry both resulting stores, access maps and frontier through the final tail-loop exits. The existing from_cache still composes enclosing exits directly after the stack loop and fails at line 57. Change its conclusion to retain the reached heap and actual Star path rather than asserting the old heap is unchanged. X86ProducerPushDeallocate.execute_at now accepts the reached heap with its derived access equality; use it in X86ProducerPushReturn.from_cache and carry the new heap through deallocation/return. Complete obligations stay scoped until these actual paths and their downstream consumers check.

Build environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c 16-19 lake build MODULE (at most two jobs). Then taskset -c 16-19 lake build and taskset -c 16-19 make check. Persistent scripts and raw logs: /workspaces/kprog-raw/formal98/. Recount reproduction: receipt.py in the receipt directory. No pending jobs. Unrelated packaging.json and other writers' dirty paths preserved. One concurrent push failed at remote ref locking; a normal push succeeded and origin/master contains the commits.

Source at final checks: 5df9efbe902b9873cac8729cb3d2d8f46c3576a8.
Receipt directory: kprog/formal/results/m5-m6-release-mov-successor-20261204/.

Commits:
2edddc5a02f575b9739305dc49cdfc4b056c1344 Mark memset tag-completion environments noncomputable
411da424e967094be76bd5d17c9cb8421ff2cb03 Migrate Cilium MOV tag writer to its prepared source value
5a86729af8cfe41dddaa8fab0a0a189413b0922c Migrate Cilium store successor to the exported loop continuation
bb74486bd4f115f7743c936809b7083f58be25ae Compose the Cilium MOV tag loop with its prepared tag
fa0b827d3d0a760508d41183eb6b9cbb347a6d06 Mark memset register-clobber definitions noncomputable
4b8adc81de119a9b3c6dba505fae79b4d9a67aee Use the exported operand-loop continuation for Cilium stores
33a44b7663c284ead8dad554c99dad280013f032 Migrate Cilium MOV writer tail through tag preparation
8132c5250afa04782b2b6d68e84c1dac496ab78a Mark memset register-store environments noncomputable
c1675e98a6d3c903c1e00dcb5f6726a29a1a0f01 Migrate Cilium MOV successor through the exported postindex and operand loop
094634e0550bd196931a7f07baad7571a48ce024 Mark memset register-completion environments noncomputable
ae6eaf7908b3c218f5adb4222498d94f1d044d33 Mark memset flag-clobber definitions noncomputable
4c3f5b8ea10a24181a5afe2e5bd595a6181ed2ca Compose the Cilium MOV suffix with prepared tags and all source steps
fb5999919ccdfeecc690b29c833834cc2de24e2e Migrate Arm64MemsetClobberVectors to current exported definitions
0893ce3869674c3114a4b830d916774abf40fa88 Migrate Arm64CiliumCallerLinkedHelperSetup to current exported definitions
3ad9ac62fca13761ba997d719a3f3c972550e3b3 Migrate Arm64MemsetClobberVectorsComplete to current exported definitions
9541d16d1cc34a0fd793d03c81fb7f699e116478 Migrate Arm64CiliumCallerLinkedHelperEntry to current exported definitions
8380c547013e9cf1f778032a74f2f055a3833ea1 Migrate Arm64CiliumCallerLinkedStackHelperEntry to current exported definitions
e3955eebff2dd503b2bc0b717190a8d37253b803 Migrate Arm64MemsetClobberReturn to current exported definitions
565cd1b19cce47434b1e2c7cf60b1d121688377b Migrate Arm64CiliumCallerLinkedABIBase to current exported definitions
97da872f7dc231789e58dc08776267160e44801a Mark memset return definitions noncomputable
da5b3fe03957786311f146fb3fef10c3e5f4e8df Derive PUSH local deallocation on the current reached heap
7b302b863345aa3244fb0838b5b37ecbff9e2a50 Mark memcpy exported-source definitions noncomputable
dc3388f6860807e99c413a5f16df98376c8fc745 Compose the PUSH scalar tail through original slot selection
3ee49299fd37591af846a4bc9f868234f7d213f0 Migrate memcpy source-tag loads to current exported temporaries
08063e6ea773bc8fe56c2bcc82e01d85d23a3420 Mark memcpy copy-entry definitions noncomputable
c0dc59e34887dbca9e70e0cb261311969cf89abe Mark memcpy transfer-source definitions noncomputable
5df9efbe902b9873cac8729cb3d2d8f46c3576a8 Mark memcpy loop definitions noncomputable
