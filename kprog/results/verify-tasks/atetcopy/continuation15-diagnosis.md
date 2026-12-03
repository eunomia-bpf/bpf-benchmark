## atetcopy15

Reconstruct 7781c68d5869b526b48467520eb0ab2d18a4bc53 plus the original
candidate12 composition retained in continuation14-candidate-relative-e578.patch.
Task worktree HEAD is 06db981e15; the full source hashes and worktree patch
identify this reconstruction separately. The header and trusted_specializer
come from the historical source point. The candidate's CMP/MOV/branch
insertion is placed immediately before the adjacent CMP/branch lowering,
after the new mask, unsigned CSEL and byte-copy lowerings. The preparation
script checks the single expected rejected hunk and records the composition.

One fresh post-3zovZd B is generated and loaded once. The stock checker
refuses before instruction analysis: `number of funcs in func_info doesn't
match number of subprogs`. Processed instructions: 0; stack: 0; refusing
B index: none. The B ELF has two GLOBAL function symbols; the P proof ELF
has three. The log is eight lines and carries the complete diagnostic.
7781c68d58 introduces the external noinline byte-copy function. The later
e2acbd78ac changes its linkage to static and records this same function-info
mismatch. This run establishes the metadata refusal at 7781c68d58; it does
not locate the later analysis-limit transition. No P-side classification
is assigned.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | 0 accepted / 16 refused | 0 accepted / 1 refused / 15 not loaded |
| Tetragon, post-3zovZd | accepted at e578d1ec88 plus candidate12 in continuation14 | refused before instruction analysis at 7781c68d58 plus candidate12 |

These counts describe the diagnostic cohort. The master application census
and the original candidate12 sixteen-program acceptance remain separate
runs. Production changes landed: none. Verification uses kprog/verify
7af777daa2130dff6b77289e410a0e3e1cdbb473 and a separate 2-vCPU, 2-GiB
Spark1 KVM guest with kernel 7.0.0-rc2+. The guest powers down after its one
load; no task guest remains. Generation source hash checks pass. P proof
SHA-256 remains 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
B SHA-256 is d055003580b36e00bd53f5d048c80b14f859e5dba244bf6d2db929e64f883ece.
The diagnostic worktree is saved at
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy15-20261203T054424Z
and removed. Raw output: /workspaces/kprog-raw/atetcopy/continuation15/.

Next: reconstruct this exact 7781c68d58 plus candidate12 source and apply
only e2acbd78ac's one-line static-linkage correction. Start from
continuation15-prepare.py, continuation15-candidate-relative-7781.patch,
continuation15-artifacts.json and `git show e2acbd78ac`. Generate changed
post-3zovZd B once, then load it once. This isolates the metadata defect
without importing intervening generator changes. If it accepts, advance
to ab681a116d with the same linkage correction; if the analysis limit is
reached, isolate 7781c68d58's scalar, probe-read, backedge and byte-copy
changes against the accepted e578d1ec88 composition. Fix forward on master,
then generate and load all sixteen before landing. This session ends at
the requested one-candidate diagnostic boundary. No external blocker.
