## atetcopy14

Reconstruct e578d1ec88a1d29ffc04320c0d70ad09220b4ab8 plus the original
candidate12 patch in task worktree HEAD e32478ccfc636407a288294ed0fb049185f32852.
The reconstructed files are arm64_sim_local_bpf.h, generate_micro_sim_proofs.py
and trusted_specializer.py. The last retains the pre-loop-layout compilation.
The overlapping branch cases compose candidate12's EFFECT with e578d1ec88's
CS predicate; the adjacent comparison list retains candidate12's LT case.
The committed preparation script and candidate-relative-e578 patch record
that composition, separately from the complete worktree-relative patch.

Fresh post-3zovZd B is accepted: 9,913,749 processed instructions,
stack 456+0, max_states_per_insn 70, total_states 510353, peak_states 2576.
The stock-verifier log has no refusing instruction. Verification uses
kprog/verify 7af777daa2130dff6b77289e410a0e3e1cdbb473 and a separate
2-vCPU, 2-GiB Spark1 KVM guest, kernel 7.0.0-rc2+. The guest powers down
when the one load finishes. Source hash checks pass. The P proof SHA-256
remains 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
The new B SHA-256 is 1ac0c327e94d47df363a81621cfea0bbc584ce4bcef45efa3d0f560d8ba8eff9.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | 0 accepted / 16 refused | 1 accepted / 0 refused / 15 not loaded |
| Tetragon, post-3zovZd | refused in baseline; candidate12 accepted in its retained run | accepted on e578d1ec88 plus candidate12 |

These are diagnostic cohort counts; application-wide counts remain the
coordinator census's responsibility. Production changes landed: none.
No P-side classification is assigned. The diagnostic worktree is saved
under /workspaces/kprog-raw/worktrees-saved/kprog-atetcopy14-20261203T053539Z
and removed. Raw output: /workspaces/kprog-raw/atetcopy/continuation14/.

Next: advance the historical reconstruction to 7781c68d58 with candidate12
integrated, generate post-3zovZd once and load the new B once. Start from
continuation14-prepare.py and continuation14-candidate-relative-e578.patch,
the retained atetcopy4/candidate12.patch, and the 7781c68d58 diff. Its scalar
and copy changes overlap candidate12; record the integration explicitly.
If that point accepts, advance to ab681a116d; if it refuses, the interval is
e578d1ec88..7781c68d58 for this request. After integrating the fix forward
onto current master, generate and load the full sixteen-program cohort
before landing. The earlier analysis-limit refusal at e2acbd78ac remains
recorded in continuation13. No external blocker remains.
