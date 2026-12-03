# arm64 Tracee arena address provenance

Baseline: `kprog/results/verify-baseline-arm64-20261202/head/`.
Tracee has 62 accepted / 154 requests with P in that baseline; 15 requests have no P.
The named cohort has 0 accepted / 44 requests with P.

All 44 named refusals form an address with a `.bss.kprog_stack` relocation
before checking the stack tag. `programs.tsv` records every program and its
refused B instruction; `baseline-instructions.txt.gz` retains the corresponding
instruction neighborhoods. These are B-side arena address formations.

The draft uses the existing pointer opacity operation on the arena base before
adding its existing index (+3/-1 production lines). It preserves the existing
tag branch and the address expression. The small address model retains its
conditional address formation through the existing packet-bounds pass and
compiles to both BPF and arm64. Its disassemblies are retained here.

Generator base: `e9d0bfd40b5b840144b41f04541f06d8fba139a6`.
Verification tool commit: `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`.
Candidate patch SHA-256: `6c5d596163054f6c683551ea6fbcd16a143bed055b0e4bd1465bc6766d84a344`.
Production commit: none. The saved draft is `/workspaces/kprog-raw/worktrees-saved/kprog-aptradd-20261203T002948Z/uncommitted.patch`.

One newly generated B was loaded once in a KVM guest on spark-9773:
`tracepoint__cgroup__cgroup_rmdir` / `post-1P8iCQ`.
The loader returned 2 (refused). The pointer-addition diagnostic was replaced
by `R1 max value is outside of the allowed memory range` at B instruction 5665:
`*(u32 *)(r1 +0) = r2`, map value size 32536, maximum offset 65673, write size 4.
The corresponding P store is `0x11c8: stur w0, [x8, #2]`, preceded by
`0x11b4: cmp w8, w9` and `0x11b8: b.hi 125c`.
The remaining range refusal has not been classified as P-side or B-side.

Candidate cohort results: 0 accepted, 1 refused, 43 not loaded.
Candidate full-application counts were not measured. There is no accepted gain
established by this check. P, verifier, kernel, and timing inputs were unchanged.

The required commit helper unconditionally selects the shared repository and
updates master; it has no detached-worktree mode. `commit-boundary.txt` records
the mismatch with the required task-worktree procedure. The worktree was dropped
and its draft saved. This receipt uses the authorized shared-tree post-drop
commit procedure. A worktree-aware commit helper, classification of the remaining
range refusal, and newly generated B checks of all named and Tracee programs
are the next steps.

Raw generation, object files, and transport output: `/workspaces/kprog-raw/aptradd/`.
The initial explicit-add draft and final pointer-opacity draft have distinct
retained generation records. Only the pointer-opacity draft was loaded.
