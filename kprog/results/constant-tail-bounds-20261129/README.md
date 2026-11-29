# Bound program-array constant keys

Follow coordinator2026-11-29T14:22Z items2 then3 under todo section0's2026-11-28T15:52Z block. The kernel, compiler flags, benchmark and images stay unchanged during the rotate. This step folds only the fixed map-size comparison. Slot loads, null checks and tail-call count/cleanup remain live. Direct live-patched tail jumps remain a separate kernel-interface item.

The bound ordinary and checked map descriptors now retain PROG_ARRAY kind and creation-time max_entries. A shared linker rule uses constant low-word assignments/copies on all CFG predecessors. A join of constant keys6/7 can establish that both are in range; unknown/clobbered/relocated values and a range crossing the bound retain the generic comparison. An entirely out-of-range key falls through without touching the program slot or counter. This is one rule for both architectures, without app selection.

Regressions use the retained Cilium installed program (keys7/6/1, source CILIUM_CALL_SIZE50), match the old78B tail emitter against each captured body, and match the separate518 Tetragon89B tail body including its stack cleanup. They verify retained slot/null/count sequences and failure branch destinations, plus unknown/boundary/partial-write/call/relocation and ARM join cases. Byte changes and actual test outcomes are collected separately; the old totals are Cilium156B/Tetragon89B against x86 JIT123B/43B. Instruction regions are not runtime speedups or whole-program byte changes.

`check.py bounds` runs the existing native-link suite and loader schema syntax checks through this directory's Makefile on CPUs16/18 under imageSH/48GiB. It does not replace the production linker or image. Raw output and receipts are kept per stage; the eventual fixed-image functional check remains separate.

The first job2502574 ended14:41:14Z with Make rc2: Rust rejected four test expressions because `Decoder` requires `into_iter()` before iterator adapters. No test or loader syntax check completed; this is not a fold validation result. The canonical2,802,976B production linker stayed byte-equal. `bounds.json/stdout/stderr` retain the entire failure. The test-only correction uses `into_iter()` and labels its follow-up `bounds2`; the Tetragon emitter check also explicitly uses its captured key2.

The same corrected job2504106 ended14:47:59Z, Make rc0/30.948s. All26 linker tests and both ordinary/checked loader syntax checks passed. The canonical production linker stayed byte-equal at2,802,976B. `bounds2.json/stdout/stderr` retain all outcomes, emitted byte counts and the two existing compiler warnings. The checked schema source exception is closed after this source validation; fixed-image functional validation is still pending.

| Region | Before | Bounds fold | x86 JIT counterpart |
|---|---:|---:|---:|
| Cilium two native tail bodies, merged6/7 and key1 |156B|132B|123B across three sites|
| Tetragon captured key2 tail including cleanup |89B|77B|43B|
| ARM common emitted tail sequence (userspace test) |88B|76B|not measured here|

The two captured Cilium bodies have identical78B encodings; both use the same validated66B folded emitter and the captured keys are in range. The x86 before-byte comparisons include the Tetragon frame cleanup. Slot loads/null checks/counter checks remain present and their branches reach the new fallthrough end. Cilium's shared native6/7 path and three JIT sites differ in static site count. These region totals are not whole-program size reductions, equal-path proofs or runtime gains. The remaining live direct-poke difference stays a kernel-interface item; no kernel change is made.

Item3 source attribution: the native tail generator explicitly creates rel32 conditionals and packages them as raw DeclareByte chunks, so the outer encoder cannot relax them. Separately, the remapped-symbol encoder widens branches for its dry layout and previously kept DONT_FIX_BRANCHES in its final pass too. The normal unremapped path already permits relaxation. The correction relaxes decoded tail instructions and the final remapped layout through one explicit end-label encoder. The temporary label is removed from the output; failure targets continue to follow the actual new end. Genuinely long branches retain near encodings. No compile flags change.

The branch-stage regressions compare captured operands independently of branch widths, verify that the bounds compare is the only removed operation, and check short/far/deleted-target/symbol-end/return-slot behavior. `bounds2` remains the exact before-byte baseline for item2; `check.py branches` records the subsequent result separately through the existing native-link test target. It does not repeat the passed loader syntax checks, whose sources are unchanged. The installed test harness supports RUST_TEST_NOCAPTURE to retain emitted counts. No branch-stage outcome is claimed before that run is collected.

The same branch job2532196 ended15:02:15Z: Make rc0/26.418s, all27 linker tests passed. Captured operands match after normalizing conditional-branch widths and destinations; only the map-size compare and its failure branch are removed by the bounds fold. The remaining counter/null branches reach the actual relaxed end. The deleted/kept/end-target, true-long-branch, return-slot and helper-relocation regressions all pass. The canonical production linker stays byte-equal at2,802,976B. `branches.json/stdout/stderr` retain the complete result and existing warnings; no test replay or C++ syntax repetition was needed.

| Region | Original | Bounds only | Bounds + relaxation | JIT counterpart |
|---|---:|---:|---:|---:|
| Cilium merged6/7 and key1 native bodies |156B|132B|116B|123B across three sites|
| Tetragon key2 body including cleanup (518 capture) |89B|77B|69B|43B|
| ARM common emitted sequence, userspace test |88B|76B|76B|not measured here|

Items2–3 are source-validated and ready for the next component/image refresh after the coordinator's explicit rotate-end line. The table measures emitted instruction regions; image installation, slot-update/delete runtime behavior, six-app functional checks, full per-program sizes and speedups remain for the fixed-image runs. Cilium's different static site counts and the Tetragon capture provenance remain as stated. The live direct-poke difference remains a kernel-interface item, with no kernel or compiler-flag change.
