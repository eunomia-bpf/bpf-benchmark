# formal105 result

Ten proof modules passed direct current-source Lean checks and were committed and pushed. Production changes 0. Proof declarations retained 26 -> 26; added admissions 0. The Push proofs carry the two actual tail stores, reached heap and deallocation through Exit, Return, Complete, local execution and the cache/GPR/local-frame readbacks. The exported NONE reader executes its actual final return transition (56 steps). The tag helper binds to block 170 in the exported global-definition list.

Commits:
e84154a263 Count the final return transition in the exported NONE reader
238080f73a Preserve resources through the actual Push tail stores and deallocation
9658acef27 Migrate X86ProducerPushExit through the actual Push tail memory
46a68d818f Migrate X86ProducerPushReturn through the actual Push tail memory
f9f70f7979 Migrate X86ProducerPushComplete through the actual Push tail memory
2a64042232 Preserve X86ProducerPushLocal across the actual Push tail stores
50f1a22302 Preserve X86ProducerPushCacheFrame across the actual Push tail stores
e3ab945901 Preserve X86ProducerPushGprView across the actual Push tail stores
8fc20aba9b Preserve X86ProducerPushLocalFrame across the actual Push tail stores
0105ba258f Preserve cache bytes across the actual Push tail stores

Application proof inventory (modules/theorem-or-lemma declarations), before -> after: Cilium 568/4725 -> 568/4725; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0. No B generation, checker loads or timing runs.
O1/O2/O4 retained scoped witnesses 4/1/1 -> 4/1/1; all six witness source hashes match. New complete obligations remain 0/0/0. M6 retired paths absent 662; frozen hashes matching 1240/1240; canonical C headers 140; additional removals 0. Existing cleanup-log.md retirement entries remain applicable.

Inherited formal103 driver ended: lake build exit 1, make check exit 2. Its final errors were Arm64ReadNone, Arm64RegisterReads, Arm64CiliumCallerConfigHalfCopy, Arm64CiliumCallerLinkSite and X86ProducerPushExit. The first and last now have passing focused checks and pushed fixes. The five-module formal104/direct.sh stopped at Arm64MemcpyReadObserve because Arm64RegisterReads.olean is absent. Its two-line noncomputable-section draft remains uncommitted in the shared tree and proof-drafts.patch.

Exact next step: read /workspaces/kprog-raw/formal105/full-close.rc and check-close.rc, waiting only while the new closure driver is active. Start with the first current-source error in full-close.log/check-close.log. Arm64RegisterReads.lean needs migration for the exported reader's register-sentinel condition (old errors at 678, 861, 926, 1304, 1324, 1358, 1752); then compile Arm64MemcpyReadObserve.lean. The read_none consumers Arm64MovImmediateSuffix.lean and Arm64MovImmediateOrdinaryCall.lean may need their composed step totals migrated from 78 to 79; use the new scan's actual errors. Continue the dependency scan through the Cilium HalfCopy and LinkSite proofs and remaining SubScalarResources uses. Run full lake build and make check to closure, and recount O1/O2/O4 at the end.

Active closure driver PID 542373, /workspaces/kprog-raw/formal105/close.sh, started about 2026-12-05T06:54Z. Estimated finish 2026-12-05T07:10Z (estimate; dependency rebuilding). Logs and rc files are in /workspaces/kprog-raw/formal105/. No generation or load process was started. The earlier queue and focused drivers have ended. Package closure remains open; the receipt snapshots running logs.

Environment: PATH=/usr/local/cargo/bin:$HOME/.elan/bin:$PATH; RUSTUP_HOME=/usr/local/rustup; RUSTUP_TOOLCHAIN=1.98.1-x86_64-unknown-linux-gnu; LEAN_NUM_THREADS=2; taskset -c16-19; lake build at most two jobs. Preserve unrelated shared-tree edits. Formal proofs use the shared-tree csub/commit.sh exception.
