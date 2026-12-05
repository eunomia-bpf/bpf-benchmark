# formal102 result

Seven memcpy proof modules compiled and pushed as seven commits. Production delta 0 lines; proof delta +72/-72; changed-module theorem/lemma declarations 64 -> 64; added admissions 0. The migrated modules represent the current exported identifiers, actual remaining lane-gate setter keys, context selector temporaries and byte-write pointer temporary.

Application proof inventory before -> after (modules/declarations): Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No program generation, checker loads or timing runs.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; source hashes matching 6/6; new complete obligations 0/0/0. M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0. Existing retirement entries remain in kprog/docs/cleanup-log.md.
Final lake build exits 1; make check exits 2. Remaining first dependency failures: X86ProducerPushExit.lean:57 (1 diagnostic), Arm64MemcpyReadByte.lean:21 (25 diagnostics), Arm64MemcpyReadIndex.lean:23 (23 diagnostics), Arm64MemcpyReadPointer.lean:27 (73 diagnostics). Whole-package M5/M6 closure remains open.

Exact next step:
1. X86ProducerPushExit.lean:40 still composes the pre-migration loop list. Replace that composition by leave_storage, stack finish_loop, X86ProducerPushExitSource.tail_scalar_to_slot (:801) and tail_slot_five_finish (:977). Derive the scalar inputs from current cached GPR/header/temp invariants, including ready.gpr_reads 3, result.cells_read, result.rsp_read and the original helper lookup. tail_scalar_to_slot reaches slot five after 115 internal steps; tail_slot_five_finish supplies actual pointer/tag stores and a Star path. Carry their reached heap and temporaries into from_cache. Then X86ProducerPushDeallocate.execute_at can deallocate that heap using preserved access; migrate X86ProducerPushReturn.from_cache and downstream complete results to that heap. No PUSH module was changed this session.
2. Continue memcpy migration at Arm64MemcpyReadByte.lean:21, Arm64MemcpyReadIndex.lean:23 and Arm64MemcpyReadPointer.lean:27. Their first errors concern noncomputable exported identifiers; compile each against current exports and resolve any ensuing statement/temporary differences. Full diagnostics are retained in full-close.log.gz and check-close.log.gz; terminal-module-summary.json groups them.
3. Run full lake build and make check, then recount O1/O2/O4. M5/M6 completion requires both checks to pass.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c 16-19. Raw scripts/logs: /workspaces/kprog-raw/formal102/. Receipt reproduction: receipt.py. No pending jobs. Unrelated shared-tree changes were preserved.
Receipt directory: kprog/formal/results/m5-m6-memcpy-context-flow-20261205.
Source at final checks: 2e5142dbbc5a9a8c2bb5e8d2d2811e91de4e3a86.

Commits:
f110b3ad504936b08f11429dd3f3ceabe1edd48f Migrate memcpy ByteLane proof to current exported identifiers
5992bbd32d62b88a400a5fd31fd65302640886ee Migrate memcpy byte-write pointer temporary to current exported identifiers
4a6315c384cd64e26aeda2ac5c26489db23c3af4 Migrate memcpy lane-gate environments to current exported identifiers
1d35e94ac056ba6a4381b5bf1c03406b043b2f33 Migrate memcpy ReadAbiContext proof to current exported identifiers
cb74141fc85e4f59bd901582cd2c517935460a88 Migrate memcpy read-context temporaries to current exported identifiers
479ffe665f2cfdbe4d83bc688ec220440068d349 Migrate memcpy ReadContextFlow proof to current exported identifiers
2e5142dbbc5a9a8c2bb5e8d2d2811e91de4e3a86 Migrate memcpy ReadDispatch proof to current exported identifiers
