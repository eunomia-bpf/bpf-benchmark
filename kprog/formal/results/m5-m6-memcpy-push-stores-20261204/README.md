# formal99 result

Seven proof modules checked and pushed in nine commits. Production delta 0 lines; proof delta +258/-62; changed-module declarations 139 -> 142; added admissions 0. The PUSH pointer/tag composition, original slot-5 condition and both store loops, and all trailing loop exits pass kernel checking. Their conclusions retain both concrete stores, the reached heap and temporaries, and unchanged access maps/frontiers. Six memcpy dependency modules pass against current exported identifiers and statements.

Application proof inventory before -> after (modules/declarations): Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No program generation, checker loads or timing runs.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; source hashes matching 6/6; new complete obligations 0/0/0. M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0. Existing retirement entries remain in kprog/docs/cleanup-log.md.
Final lake build exits 1; make check exits 2. Remaining modules: X86ProducerPushExit.lean:57 (one diagnostic) and Arm64MemcpyReadCall.lean:11 (33 diagnostics). Whole-package M5/M6 closure remains open.

Exact next step:
1. In kprog/formal/KProgFormal/ClightRefinement/X86ProducerPushExit.lean:40, compose leave_storage and the stack loop, then X86ProducerPushExitSource.tail_scalar_to_slot and the new tail_slot_five_finish. Derive their inputs from the reached cache result and retained layout/header/gpr/temp invariants. The new suffix executes the original slot-5 pointer and shared tag-word stores and exits every original trailing loop, retaining the reached heap and final temporaries. Its access equality is the input to X86ProducerPushDeallocate.execute_at. Change from_cache to return the reached heap and Star path, then migrate X86ProducerPushReturn.from_cache to free and return from that heap. Current from_cache still skips the scalar tail and asserts the old heap.
2. In kprog/formal/KProgFormal/ClightRefinement/Arm64MemcpyReadCall.lean:11, move exported-identifier-dependent definitions into a noncomputable section, build that module and continue the dependency scan. Read full-end.log.gz and terminal-module-summary.json for the retained diagnostics. Run full lake build and make check after the next proof changes.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c 16-19. Raw scripts/logs: /workspaces/kprog-raw/formal99/. Receipt reproduction: receipt.py. No pending jobs. Unrelated Arm64MemsetClobberFlags.lean and packaging.json changes were preserved. The initial virtual-address limit prevented thread creation; removing that shell limit allowed the configured two-thread builds to complete.
Receipt directory: kprog/formal/results/m5-m6-memcpy-push-stores-20261204.
Source at final checks: c95757a1e8db9d7aa371fc0f971d16ca3748898a.

Commits:
6736c65c7e106960bfab49f39c7d6c467b9698e9 Migrate memcpy ABI reads and branch temporary to current exports
f4e39fa9b91e5b5ee5dd395ae9076a86d7c2fe2b Migrate memcpy destination-tag reads to exported temporaries
bbcf92fdc3369f6948a9c0e6537565ede299b931 Carry the PUSH slot-five heap through all original trailing loop exits
c95757a1e8db9d7aa371fc0f971d16ca3748898a Migrate memcpy pointer route and register reads to current exports
eb08049535feff802f8a63d1c6491f49bfde563b Migrate memcpy stack route and SP reads to current exports
7fcb198b2e480f3bdaf806a5eb0567234aabf45b Mark memcpy arm-selection definitions noncomputable
6f3a8cda0197405eabbfaa23a5e445b78e85c138 Execute original PUSH slot-five condition and both store loops
efe016b838dbdce475fa2df0c48239b0e0a0001d Mark memcpy stack definitions noncomputable for exported identifiers
4fc072f9d9f437fc7fc6892eaff9436e7e840fad Compose original PUSH pointer and shared tag-word stores with reached heaps
