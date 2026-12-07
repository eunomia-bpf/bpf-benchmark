Formal285 migrated the local RSP word-arm proof to the exported wrapper arm.
Proof commit (production changes: 0):
49abd90267ed97ddd20b64abd3cecff06c8c86d9 — Migrate RSP release word proof to the exported wrapper arm (15 added / 14 removed proof lines).
Word entry uses Select.wordArm and reaches the provider in 2 transitions. Its direct release_mem store returns in 3 transitions. The arm updates only t113.
Provider traces, supplied memory, store/readback, permissions, nextblock and frame conclusions remain explicit.
Local returned/execute/selected statements add the release_mem temporary observation. enter/execute start at Select.wordArm. All local signature/definition changes are recorded in signature-comparison.json.
No higher-level memory/register refinement statement or native invariant structure was edited. Caller migration remains incomplete.
The wrapper establishes release_mem in Loop.wrapperTemps. View.header is a memory observation, and Core currently records binding/index/offset/old/next only; the temporary observation must be carried from initialization through internal caller invariants. The patch does not claim that a memory header alone proves a temporary read.
Targeted word build: pass. Word axiom-report build: pass; new axioms / unfinished proofs: 0 / 0.
Existing axiom dependencies: propext, externalFunctionsSem, inlineAssemblySem, Classical.choice, Quot.sound.
Full make check: source 49abd90267ed97ddd20b64abd3cecff06c8c86d9; exit 2; finished 2026-12-07T19:05:26.973775+00:00.
First failure: KProgFormal/ClightRefinement/X86RegisterWriteRspReleaseByteLoop.lean:59:99, source-shape equality. Additional diagnostic lines: 73, 121, 143, 150, 179.
The first byte-loop failure still extracts s_x86_sim_inline_arm_ALU_REG_115 and expects the earlier loop-body shape.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash changes: 0/571 application sources and 0/6 scoped witnesses.
Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only).
Exact next step: extract ByteLoop.parts from Select.byteArm; restate the source-shape equality, byte-loop entry/decisions/advance and from_table composition over the current exported transitions. Then migrate ByteCall to its direct release_mem store, carry that pointer observation from wrapper initialization through internal invariants, and update WordCacheFrame/OuterComplete callers without silently strengthening native refinement assumptions. Generalize the wrapper shape to the existing cache base where needed. Run make check once after the next proof group.
Blocker: full check stops at the byte-loop source-shape theorem above; higher-level caller migration has not yet been checked. No background jobs remain.
Evidence: kprog/results/verify-tasks/formal285/ and /workspaces/kprog-raw/formal285/. Proof-only shared-tree task; no task worktree was created.
