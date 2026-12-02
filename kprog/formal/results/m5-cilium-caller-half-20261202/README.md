Clight sources were regenerated at `d046ba65a7b1635b662806e5da7563f742a91f26`. The 61 exported Lean files are listed in `clight-exports.sha256`. The regenerated Arm64Entry source declares `__a64_sp` with type `tlong`.

The final aggregate check completed successfully with 193 jobs. It covers the thirteen new modules and their dependencies. `Queries.lean` checks five public interfaces and prints eighteen axiom-dependency queries; its recorded exit status is zero. Those queries contain the imported external-function and inline-assembly relations and standard Lean axioms. They contain no `sorryAx` or `Lean.ofReduceBool`.

The new source proofs cover the actual kind6 fault call and scalar return, the zero-fault access prefix, the immediate offset 12, X9 tag2/source3 dispatch, both runtime context guards, X9's pointer-cell load, the actual two-byte memcpy, unsigned local read/extension, all read continuations, the composed read prefix, the complete result-tag loop, scalar-call arguments and post-writeback loop. Pointer-cell and native-address correspondence remains an explicit interface obligation.

Application-named source inventories, including private theorem and lemma declarations: Cilium 488 modules / 4308 declarations before, 501 / 4402 after. OTel, BCC, Tracee, Katran and Tetragon each remain 0 / 0 in this inventory. The snapshots and exact scope are in `counts.json`.

The fourteen implementation commits contain 1536 added and 3 removed Lean proof lines, with zero production lines. `commits.tsv` separates proof and record changes for each commit. All changes are under `kprog/formal`.

The initial whole-library attempt reported ten required-target failures, recorded in `initial-library-status.tsv` and `raw-attempts.tar.gz`. General linking equality checks reached the task's memory cutoff. Initial parallel export compilations exceeded the task's memory allowance and were stopped; subsequent compilations were serialized on CPUs 16-19 with a 7.4 GiB job-group PSS cutoff.

The scalar helper body is retained at `/workspaces/.agent-state/kprog-lanes/coordinator/cx/formal9/pending/Arm64CiliumCallerConfigHalfScalarStore.lean`. Its latest cached-statement attempt reached the memory cutoff. The next source step is that real word/tag writer, followed by composition with the native label30 result and continuation to label34. The checked arithmetic facts expose the numeric-pointer memcpy boundary and the next unsigned-long ADD-by-34 boundary.

The existing simulator, native programs, verifier, kernel and benchmark entry are unchanged by these commits. No performance or stock-verifier application runs were performed in this task.
