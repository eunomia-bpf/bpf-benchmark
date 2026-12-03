## atetcopy16

Reconstruct 7781c68d5869b526b48467520eb0ab2d18a4bc53 plus candidate12
from continuation15-candidate-relative-7781.patch. Apply only the one-line
static-linkage correction from e2acbd78acb8d05738a83339ca1ffb90d021a663.
The header, generator and trusted_specializer originate at 7781c68d58;
the task worktree starts at 54ca400e357875d022a7a5cfdf772ab063464de7.
Preparation, patches and source hashes identify this historical combination.

One fresh post-3zovZd B is generated and loaded once. The checker reaches
instruction analysis and refuses B3996: `R1 bitwise operator ^= on pointer
prohibited`. It processes 15,896 instructions; stack depth 480;
max_states_per_insn 4, total_states 334, peak_states 311.
B3990 loads a map-value pointer with fixed offset 144. B3989 bounds the
scalar offset to 0..16383 and B3991 adds it to that pointer. B3995 copies
the resulting pointer to R1. B3996 performs XOR -1 on R1; B3997 shifts
right 63. The retained final 48 log lines carry the register states and
branches B3950, B3962, B3979..B3981 preceding this refusal. This establishes
an earlier pointer-operation refusal in the historical combination; it
does not locate the later analysis-limit transition. No P-side classification
is assigned.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | 0 accepted / 16 refused | 0 accepted / 1 refused / 15 not loaded |
| Tetragon, post-3zovZd | continuation15: function metadata refusal, processed 0 | B3996 pointer XOR refusal, processed 15896 |

These are diagnostic cohort counts. The master application census and
candidate12's earlier sixteen-program acceptance remain separate runs.
Production changes landed: none. Verification tool commit is
7af777daa2130dff6b77289e410a0e3e1cdbb473. A separate 2-vCPU, 2-GiB
Spark1 KVM guest runs kernel 7.0.0-rc2+ and powers down after the load.
Generation source hash checks pass. The B ELF has one GLOBAL function;
the P proof has three. The P proof SHA-256 remains
036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
B SHA-256 is 948e1a801db3beea7b083d7bc5f30f021ba3708309fd8c1d168e639a0ed37bf1.
Raw output is /workspaces/kprog-raw/atetcopy/continuation16/.
The worktree is saved under
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy16-20261203T055445Z
and removed.

Next: reconstruct continuation16-prepare.py's composition and apply only
ab681a116d0a02c130dc879ac9ff8f01130bf464's production line in
arm64_sim_local_bpf.h: retain ADDRESS_OPACITY immediately after reading
the map-value pointer in READ_FAULT_INTO. This advances the historical
source to ab681a116d with candidate12 and static linkage. Generate changed
post-3zovZd B and load it once. Start from continuation16-prepare.py,
continuation16-candidate-relative-7781.patch, continuation16-artifacts.json,
continuation16-refusal-context.txt and `git show ab681a116d`.
If it reaches the analysis limit, isolate 7781c68d58's scalar, probe-read,
backedge and byte-copy changes against accepted e578d1ec88 plus candidate12,
keeping the linkage and pointer-type corrections in the composition.
Fix forward on master and generate/load all sixteen before landing.
This session ends at the requested one-candidate diagnostic boundary.
No external blocker remains.
