Formal286 migrated the exported RSP byte arm and internal release-pointer invariant.
Proof commits (production changes: 0):
45f3a12cb6bc14fe43e13bbfb2ee46b129daf423 — Migrate RSP byte loop to the exported wrapper arm (3 added / 3 removed proof lines).
770814f35c639d79973d610b873b586433a9f3ea — Migrate RSP byte call proof to the direct wrapper store (10 added / 9 removed proof lines).
4cbc20fbba74116708066e2ccc834b8a4e4e561c — Carry the wrapper release pointer through internal byte invariants (84 added / 69 removed proof lines).
ByteLoop.parts now extracts Select.byteArm; source, entry, guards, selection, advance, exit and fallback prove the exported transitions.
ByteCall returns through the direct release_mem store in 3 transitions and updates only t114; its local returned/execute/selected statements explicitly take releaseMem.
Shape, Loop and Select wrapper entries support the existing cache base, defaulting to zero; source transition counts remain unchanged.
Core records stack/base and releaseMem. core_initialized proves the observation from Loop.wrapperTemps and inner initialization; byte, word, selection and lane updates preserve it.
ByteComplete and ByteCompleteFrame carry this internal invariant and start execute at Select.byteArm. Local byte/word cache-frame selected compositions pass releaseMem explicitly.
Higher-level native memory/register refinement statements and native-state assumptions were unchanged. OuterComplete now imports its frame-call dependency directly.
Changed local declarations and signatures are recorded in signature-comparison.json, including 27 extracted signature comparisons.
Targeted byte-loop, byte-call, byte-complete, byte-frame and word-frame builds: pass. Wrapper base generalization and Core initialization/preservation are covered by those builds.
Axiom report: pass; new axioms / unfinished proofs: 0 / 0. Existing dependencies: propext, externalFunctionsSem, inlineAssemblySem, Classical.choice, Quot.sound.
Full make check: source 4cbc20fbba74116708066e2ccc834b8a4e4e561c; exit 2.
First failure: KProgFormal/ClightRefinement/X86RegisterWriteRspReleaseAdvance.lean:31:98, source continuation/type equality. Additional diagnostic lines: 65, 94, 122, 134, 140.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash changes: 0/571 application sources and 0/6 scoped witnesses.
Retained checker verdicts from the previous receipt: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).
Exact next step: migrate Advance.parts to the exported inner loop in s_x86_sim_inline_arm_ALU_REG_122 and extract frameCall separately from the exported wrapper. Restate source/advance/prepare/after_last for the actual inner and wrapper continuations, then update CallFrameEntry/CallFrameComplete at that frontier. Carry the checked Core stack/base/releaseMem into OuterComplete and OuterCacheFrame, using core_initialized over wrapperTemps and the generalized wrapper entry. Keep higher native refinement assumptions unchanged and record local signature changes. Run make check after the group.
Outer caller drafts are retained only as /workspaces/kprog-raw/formal286/X86ReleaseOuterComplete-caller-draft.patch and X86ReleaseOuterCacheFrame-caller-draft.patch; they were not committed as proofs and require the corrected Advance continuation before completion.
Blocker: full check stops at Advance:31:98. Outer caller migration has not been checked beyond that dependency.
No background jobs remain. Proof-only shared-tree task; no task worktree was created.
Evidence: kprog/results/verify-tasks/formal286/ and /workspaces/kprog-raw/formal286/.
