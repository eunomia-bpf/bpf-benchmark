Formal284 migrated the RSP release-loop and selector statements to the current exported wrapper and recorded the next full-check failure.
Proof commit (production code changes: 0):
3b503b2268ee7b4bac9f71b9ca7351b0c6a7e2fd — Restate RSP release entry and selection over exported wrapper transitions (73 added / 93 removed proof lines).
Checked wrapper selection: 12 transitions; generic first inner decision: 22; table-to-first-decision: 40; table-to-selected-arm: 49.
Loop and selector targeted build: pass. Word dependent targeted build: exit 1.
Memory is preserved by the entry and selection paths. The operational endpoints include the wrapper's mem/old/new assignments and enclosing continuation.
The selector extracts the word/byte arms from the current iteration instead of naming earlier export fragments.
Local operational signature changes are explicit in signature-comparison.json: enter now exposes layout, binding/header, from/to reads and signed selection facts; from_table and selector expose stack/header reads. These are premises, not new axioms.
Native invariant structures and higher-level memory/register refinement signatures were not edited; their caller migration remains incomplete. Existing header facts are in X86ReleaseProvider.View.header, constructed by initialized_views_with_reads.
New axioms / unfinished proofs: 0 / 0. Axiom reports retain propext, externalFunctionsSem, inlineAssemblySem, Classical.choice and Quot.sound.
Full make check: source 76ed35a0fbe76b1fec992a391964be4e4d29ddd1, containing proof commit 3b503b2268; exit 2, finished 2026-12-07T18:53:34Z.
First failure: KProgFormal/ClightRefinement/X86RegisterWriteRspReleaseWord.lean:77:89, unsolved goals. Additional diagnostics: line 146 (return rewrite), line 239 (selected-arm composition).
The current word arm stores through release_mem; the legacy word theorem still starts at the earlier numbered fragment and expects a binding-header load in its return path.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash changes: 0/571 application sources and 0/6 scoped witnesses.
Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only task).
Exact next step: migrate X86RegisterWriteRspReleaseWord.enter/returned/execute/selected to Select.wordArm and its direct release_mem store. Carry the wrapper's pointer observation into that operational proof from existing initialization, preserving native state assumptions and store/readback/frame conclusions. Then migrate byte-arm and advance/outer-loop continuations in dependency order and run make check once.
The existing shape entry uses a zero-offset stack header; higher-level views have a general base. Carry that offset through the shape proof where the caller needs it rather than restricting a native view.
Blocker: current word provider/store proof describes the earlier export; the full check stops there. No running jobs remain.
Evidence: kprog/results/verify-tasks/formal284/ and /workspaces/kprog-raw/formal284/. Proof-only shared-tree task; no task worktree was created.
