Formal283 recorded the first failing full-check obligation after completing the checked wrapper composition.
Proof commits (production code changes: 0):
851dad5063e562eff2ab84819de3d69c423ba692 — Align byte and full-width RSP proof leaves with current exported fragments (3 added / 3 removed proof lines).
80ea87837c8feffb0fed065068c8ede4e73f2781 — Prove stack-header layout and actual RSP wrapper/table entry (106 added proof lines).
Targeted builds pass for X86RegisterWriteRspPartial, X86DwordRspSetup, X86QwordRspSetup, X86RegisterReadValue and X86RegisterWriteRspReleaseShape.
Checked wrapper selection: 12 transitions; first inner release decision: 22; composition from the original table frontier: 40.
The proofs preserve memory and account for wrapper mem/old/new assignments and the enclosing wrapper continuation.
The required observation already exists: X86ReleaseProvider.View.header reads Mptr at binding offset 8. X86ProducerHeaderViews.initialized_views_with_reads constructs it from reads 1 at lines 107-108; ready.cache_view and complete.cache_view carry it with existing raw-SP observations. No invariant strengthening is needed.
Existing theorem assumptions receive no additions; added axioms/unfinished proofs: 0/0. Existing X86RegisterWriteRspReleaseLoop source and conclusions remain unchanged.
The legacy generic enter has no binding/header premise. Its 11-transition conclusion and from_table's 29-transition conclusion omit real wrapper temporary assignments and the wrapper continuation. They have not been derived from their present premises.
Full make check: source 80ea87837c8feffb0fed065068c8ede4e73f2781; running; PID 1883887; estimated finish 2026-12-07T18:45Z.
First failure: KProgFormal/ClightRefinement/X86RegisterWriteRspReleaseLoop.lean:34:0, not a definitional equality; additional diagnostics at 36, 38 and 69. The previous byte/dword/qword setup failures are aligned by the first commit.
Check environment: Rust present, CPUs 16-19, LEAN_NUM_THREADS=2, per-module -j1; two concurrent Lean processes observed.
Raw check log: /workspaces/kprog-raw/formal283/check-build.log; live stage status: /workspaces/kprog-raw/formal283/check-status.json. The receipt's check log/status are snapshots if the stage is still running.
Inventory before -> after, application modules/theorems: Cilium 571/4798 -> 571/4798; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
O1/O2/O4: 4/1/1 -> 4/1/1. Hash changes: 0/571 application sources and 0/6 scoped witnesses.
Retained checker verdicts: OTel 1/1; Tracee 4/4. New B generations/comparisons/loads: 0/0/0 (proof-only task).
Exact next step: use Shape.from_table_with_header to migrate release-loop/select caller composition, supplying the header from existing cache_view.header. Preserve native semantic postconditions while reconciling the old 11/29 operational counts, temporary environment and continuation with the checked 22/40 contract; rebuild dependents in order. Collect the running check's final status when present.
Blocker: the requested unchanged generic operational conclusion is underived and omits source operations; construction-side facts do not enter its current signature. The actual native-state invariant already contains the missing local observation.
Evidence: kprog/results/verify-tasks/formal283/ and /workspaces/kprog-raw/formal283/. No task worktree was created: the assigned step directs proof-only shared-tree commits.
