# formal100 result

Twelve memcpy proof modules checked and pushed in twelve commits. Production delta 0 lines; proof delta +65/-36; changed-module theorem/lemma declarations 120 -> 120; added admissions 0. Current exported temporaries, noncomputable identifiers, destination routes, mask setup, action dispatch, shared tag-word preparation and byte guards are represented by the checked proofs. The actual nonzero-action statement is extracted from its exported dispatch branch and reused for tag preparation.

Application proof inventory before -> after (modules/declarations): Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No program generation, checker loads or timing runs.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; source hashes matching 6/6; new complete obligations 0/0/0. M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0. Existing retirement entries remain in kprog/docs/cleanup-log.md.
Final lake build exits 1; make check exits 2. Remaining first dependency failures: X86ProducerPushExit.lean:57 (1 diagnostic), Arm64MemcpyLaneGates.lean:19 (10 diagnostics), Arm64MemcpyReadContext.lean:25 (39 diagnostics), Arm64MemcpyByteWrite.lean:16 (18 diagnostics). Whole-package M5/M6 closure remains open.

Exact next step:
1. In kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExit.lean:40, compose leave_storage and the stack loop, then X86ProducerPushExitSource.tail_scalar_to_slot and tail_slot_five_finish. Derive inputs from the reached cache result and current layout/header/gpr/temp invariants. Carry the reached heap, temporaries and Star path through from_cache, then use X86ProducerPushDeallocate.execute_at and migrate X86ProducerPushReturn.from_cache to deallocate/return from that heap. The current from_cache still skips the scalar tail and asserts the old heap. This session did not modify those PUSH modules.
2. Continue the memcpy dependency migration at Arm64MemcpyLaneGates.lean:19, Arm64MemcpyReadContext.lean:25 and Arm64MemcpyByteWrite.lean:16. Their first diagnostics require noncomputable definitions; compile each against the current exports and continue through any resulting statement/temporary mismatches. Read full-close.log.gz, check-close.log.gz and terminal-module-summary.json in the receipt directory.
3. Run the full lake build and make check after the next changes, and recount O1/O2/O4. M5/M6 completion still requires both checks to pass.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c 16-19. Raw scripts/logs: /workspaces/kprog-raw/formal100/. Receipt reproduction: receipt.py. No pending jobs. Unrelated shared-tree changes were preserved.
Receipt directory: kprog/formal/results/m5-m6-memcpy-read-store-20261204.
Source at final checks: 3af731b7c2ff793afcff031551bfb571ac21d315.

Commits:
3af731b7c2ff793afcff031551bfb571ac21d315 Migrate memcpy ByteGates proof to current exported temporary
1ee6862d75f207a5094bf5e5833e7f715a961988 Migrate memcpy DestinationRoute proof to current exported statements
4a09a822d43b0f51d99263c99c36abf88a1eef2f Migrate memcpy StoreMask proof to current exported statements
410245ef160c8d090d0476310bf8d6009c09d7bd Migrate memcpy TagWrite proof to current exported temporary
c4696846cf9b061504fd58608e6cfdccc98c6b6d Mark memcpy read-call definitions noncomputable for exported identifiers
8e5f1c571358f2b266525c7761f29b56df0bdd41 Mark memcpy read-offset definitions noncomputable for exported identifiers
cf8a75861411fbcf2a90f7da8a230a7166ed81f4 Mark memcpy read-selection definitions noncomputable for exported identifiers
dc671c5fa7315c64d2c36dc7907ba114c0e2f5b3 Mark memcpy reader-source definitions noncomputable for exported identifiers
3d5a0c59bb7539cd6f8c9d9501f1467378c6d8e2 Mark memcpy read-tag definitions noncomputable for exported identifiers
dbff6b3a0f344fe70a06b0ab0a6744e8d8ffa684 Select original memcpy nonzero action branch from current export
0b27b3e4b1023a826048960f415ca4006a86c7d3 Migrate memcpy store-index bias temporary to current exports
22061566975e03de4f8e13ea8b02d8eb46331c27 Migrate memcpy tag preparation to actual action branch and header temporary
