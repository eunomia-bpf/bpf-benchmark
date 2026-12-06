aframe138: arm64 post-TNNfTY promotion-memory diagnosis

Saved candidate commit (unlanded): 19b254f6300e81ba1061889d2c7f7429c20edb99 — Preserve saved arm64 copy-tail candidate for promotion diagnosis.
This reapplies 9ff8e6f39b and 4e4d797935 on master 6783070667. The focused test passes 264 tail cases and 396 adjacent load/store pairs.

Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generation and zero loads; full application counts remain with the coordinator census.
The retained c3553ab386 B remains refused: B24753 / P0x3314, 16,777,217 processed instructions, 440-byte frame.
No new B exists, so bsame, claim, load, index-add and acceptance landing have not run. Verification-code source for this candidate is 19b254f630; there is no new-load verification-tool commit.

Measured cause: trusted_arm64_arm64_sim_xdp has 589,013 allocas and 592,105 basic blocks after simplifycfg. The pass manager reports 6,168,587 instructions; the streaming census counts 6,688,436 including debug records.
Types: 409,031 i64, 76,457 i8, 60,769 ptr, 42,651 i32 and 38 i16 allocas. The persistent register unions account for 31 allocas.
Source temporaries include 49,310 __a64_l_reg, 16,164 __lf, 12,186 __a64_mat_base and 10,314 __a64_write_old_sp. The selector declaration is kprog/arm64/arm64_sim_local_bpf.h:447. Two [31 x ptr] cell tables have 33,683 and 19,799 recorded uses.
The evidence identifies the large entry function and its repeated scalar temporaries as the promotion workload; it does not attribute measured allocation bytes to individual variables.

The initial tracing wrapper stopped because /usr/bin/time is absent. It preserved the 167,850,396-byte unoptimized input. The corrected run_opt.py measures resource usage directly, applies the 6 GB limit to each opt process, and records pass traces. There are three compiler experiments; no guest loads.
Pipelines: baseline function(simplifycfg),default<O2>; scalar-first function(simplifycfg,mem2reg),default<O2>; local-first function(early-cse,simplifycfg),default<O2>.
The local-first trace reaches SROA with 5,315,548 instructions (853,039 fewer than baseline). This is an intermediate compiler count, with no bytecode or checker verdict yet.

Background jobs at receipt time:
baseline: PID 431072, running; result /workspaces/kprog-raw/aframe138/baseline.json; log /workspaces/kprog-raw/aframe138/baseline.log.
scalar-first: PID 431073, running; result /workspaces/kprog-raw/aframe138/scalar-first.json; log /workspaces/kprog-raw/aframe138/scalar-first.log.
local-first: PID 433122, running; result /workspaces/kprog-raw/aframe138/local-first.json; log /workspaces/kprog-raw/aframe138/local-first.log.
Expected finish: approximately 2026-12-06T03:55:34.685820+00:00 (estimate). All use the captured input under /var/tmp/kprog-tmp/aframe138 and scripts under /workspaces/kprog-raw/aframe138; none depends on the removed worktree.

wt.sh drop saved the candidate under /workspaces/kprog-raw/worktrees-saved/kprog-aframe138-20261206T034454Z and removed its task worktree. No production change landed.
Exact next step: read baseline.json, scalar-first.json and local-first.json and the last completed pass in their logs. If a reordered pipeline fits 6 GB, restore 19b254f630 in a fresh task worktree, implement that semantics-preserving pipeline in kprog/arm64/trusted_specializer.py with freeze evidence, commit and generate this request with that worktree gen.py. Compare with the retained aframe134 B using bsame.py, claim only a different B, load it once, add the verdict, then land a named gain or save/drop the candidate. If all pipelines exceed 6 GB, factor the repeated copy-tail prefix operations in arm64_copy_tail_entries to reduce temporary expansion, preserving exact native branches, register updates and constant offsets; the receipt provides the baseline allocation census.
Blocker: generation memory remains unresolved; the compiler experiments have not produced B at receipt time.
