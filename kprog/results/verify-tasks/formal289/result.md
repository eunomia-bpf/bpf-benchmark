Formal289 completes call-frame clearing through the two exported prefixes and the six pointer loops. Production changes: 0.
2c873c62e27a5ece78d98008a3df11a39b14cb06 — Prove exported two-command call-frame pointer arms (proof +69/-361; signatures +284).
ecdcacf0d1a2beb743f79919ad534a248f83914e — Compose call-frame completion through both exported prefixes (proof +91/-18; signatures +6).
15d694c34bf6f9096b97d2a1f2ded462b3547f3a — Carry exported release wrapper state through frame callers (proof +68/-68; signatures +72).
ClearWord now proves the two-command pointer arm length, source shape, read and null-store effects. Clear derives its one store from initial writable rights and frames other blocks.
Complete executes cells_run, word_run and all six pointer loops, deriving the Fin 7 bound and preserving View, Ready, access, nextblock and the original Frame conclusion. The exported body/call/from_site statements retain their existing assumptions and conclusions.
OuterComplete and OuterCacheFrame now use Core stack/base/releaseMem, core_initialized over wrapperTemps and wrapperContinuation. Local execute selects the increasing wrapper branch; higher native refinement assumptions are unchanged. Changed local statements and removed obsolete arm statements are recorded in signature-comparison.json.
Targeted ClearWord/Clear, Complete and both Outer builds pass. Axiom report: 23 declarations pass; new axioms / unfinished proofs 0 / 0. Dependencies remain propext, externalFunctionsSem, inlineAssemblySem, Classical.choice and Quot.sound.
Full make check source: 15d694c34bf6f9096b97d2a1f2ded462b3547f3a; completed with exit 2. First failure: KProgFormal/ClightRefinement/X86FullWidthReleaseReturn.lean:145:4; composed run starts at exported ALU statement s_x86_sim_inline_arm_ALU_REG_120, while its theorem expects s_x86_sim_inline_arm_ALU_REG_110. Same mismatch at X86FullWidthReleaseCacheFrame.lean:149:4.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash differences: 0/571 application sources; 0/6 scoped witnesses.
Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).
Exact next step: migrate the local X86FullWidthStorage/ReleaseReturn and ReleaseCacheFrame source frontiers from old ALU statement 110 to exported statement 120, proving the selected storage path and retaining higher native-state assumptions and conclusions; then continue dependency order and make check. The present call-frame step is complete, with the next failing check recorded.
No background jobs remain. Full check status: /workspaces/kprog-raw/formal289/check-status.json; log: /workspaces/kprog-raw/formal289/check-build.log.
Evidence: kprog/results/verify-tasks/formal289/ and /workspaces/kprog-raw/formal289/. Proof-only shared-tree task; no task worktree was created.
