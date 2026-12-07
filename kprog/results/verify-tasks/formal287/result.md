Formal287 migrated the RSP advance and frame-helper entry to the exported wrapper continuation.
Proof commits; production changes: 0.
3dffb30c846c7439970f9199994e993b1838d9be — Follow the exported RSP release loop and wrapper continuation (19 added / 13 removed proof lines).
e5a07e2f3d2d434ed1b14156330886ff3c000b1c — Carry the exported RSP wrapper exit into frame helper entry (6 added / 5 removed proof lines).
Advance extracts its counted loop from arm_ALU_REG_122 and its frameCall separately from the wrapper export. Its source equality uses the generic inner continuation. Final exit includes wrapperContinuation: exit takes 7 transitions and after_last takes 11.
Frame entry uses exported t12/t13 temporaries and from_last composes the actual wrapper exit with helper entry in 23 transitions.
Targeted Advance and X86CallFrameEntry builds pass. The axiom report for 13 declarations passes; new axioms / unfinished proofs: 0 / 0. Existing dependencies: propext, externalFunctionsSem, inlineAssemblySem, Classical.choice, Quot.sound.
Higher-level refinement statements and native-state assumptions remain unchanged. Changed local signatures are recorded in signature-comparison.json.
Full make check: source e5a07e2f3d2d434ed1b14156330886ff3c000b1c; PID 1944831; completed with exit 2.
First failure: KProgFormal/ClightRefinement/X86CallFrameStages.lean:9:2, expected original frame slot loop.
The exported afterSp now contains two prefix fragments before the six guarded slot loops. The old extractor expects the first fragment to be a slot loop. Those source prefixes need their own semantics before frame completion can compose.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash changes: 0/571 application sources and 0/6 scoped witnesses.
Retained checker verdicts from the preceding receipt: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).
Exact next step: restate CallFrameStages.source over the exported afterSp prefix and six actual guarded loops; prove the two prefixes with their actual temporary and memory effects, then compose CallFrameComplete. Apply the saved CallFrameComplete wrapper-continuation draft. Continue OuterComplete and OuterCacheFrame using Core stack/base/releaseMem and core_initialized over wrapperTemps; keep their higher native refinement assumptions unchanged. Validate each dependent group and run make check.
Three caller drafts are saved only under /workspaces/kprog-raw/formal287/: X86CallFrameComplete-caller-draft.patch, X86ReleaseOuterComplete-caller-draft.patch, X86ReleaseOuterCacheFrame-caller-draft.patch. The outer drafts carry releaseMem and the existing base, and require the frame-prefix proof before validation. No draft is committed as a proof.
Blocker: make check stops at CallFrameStages:9:2. Frame completion and outer callers remain at this frontier.
No background jobs remain. Proof-only shared-tree task; no task worktree was created.
Evidence: kprog/results/verify-tasks/formal287/ and /workspaces/kprog-raw/formal287/.
