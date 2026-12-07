Formal288 proves the exported call-frame prefixes and repairs stage extraction. Production changes: 0.
c355fe2fc1079df83c278602ae314766c9638322 — Prove the two exported call-frame prefix semantics (362 added proof lines).
2cbb0387c0fcc58624e55f59a8657b6ceef342f8 — Extract call-frame stages after both exported prefixes (11 added / 4 removed proof lines; 170 signature-record lines).
Prefix 1 computes cells for arbitrary raw SP in 5 or 9 transitions, preserves memory and the binding/SP inputs, and proves the count is zero through six.
Prefix 2 takes 17 transitions for zero cells and 27 for positive counts through six. Its store clears the low 4*n tag bits, derives success from initial writable access, and preserves access, allocation frontier, other-block loads and binding/SP inputs.
The complete exported afterSp shape is prefix 1; prefix 2; six guarded pointer-clearing loops. The original guard/skip/loop-exit proofs pass on this extraction.
Targeted Prefixes and Stages builds pass. Axiom report for 13 declarations passes: new axioms / unfinished proofs 0 / 0. Dependencies remain propext, externalFunctionsSem, inlineAssemblySem, Classical.choice and Quot.sound. The final cell bound uses a kernel-checked arithmetic proof.
Higher-level refinement statements and native-state assumptions are unchanged; local signatures are in signature-comparison.json.
Full make check source: 57345f628a9f52fb49f6a1a2a53e7ed1cc7b10de; completed with exit 2.
First failure: KProgFormal/ClightRefinement/X86CallFrameClearWord.lean:14:70, the eight-primitive-command length proof fails on each exported two-command pointer arm.
Frame completion has not yet been migrated through the two prefixes. The current first failure is recorded with its source commit; no completion result is assumed.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash differences: 0/571 application sources; 0/6 scoped witnesses.
Retained checker verdicts from the preceding receipt: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).
Exact next step: migrate X86CallFrameClearWord from eight primitives and nested tag/pointer loops to the exported pointer read plus volatile null store; migrate X86CallFrameClear accordingly. In CallFrameComplete, run cells_run and word_run once before chain_run, derive the Fin 7 count from cells_bounded, preserve View/Ready through the tag store, and carry the existing frame conclusion through all six pointer loops. Apply the formal287 saved wrapper-continuation caller draft, then continue OuterComplete/OuterCacheFrame using Core stack/base/releaseMem and core_initialized over wrapperTemps. Keep higher native refinement assumptions unchanged; build dependent groups and run make check.
Blocker: make check stops at CallFrameClearWord:14:70.
No background jobs remain. Proof-only shared-tree task; no task worktree was created.
Evidence: kprog/results/verify-tasks/formal288/ and /workspaces/kprog-raw/formal288/.
