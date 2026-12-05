# Current-master x86 frame cohort refresh

Status: generation is running; the permitted background-job handoff boundary is reached. Production changes, production commits, landings, B comparisons, frame measurements, claims and new loads: zero.

Source and verification snapshot: 9f1f7cd83b5b389ed13cc0cf5376f790c603c00f. Task worktree: /var/tmp/kprog-worktrees/kprog-xframe61. Source-identity.json records verification-file hashes and the packaged verify-b hash. Generation uses this worktree's gen.py. The compiler, P, checker, loader and application sources have no changes.

The named cohort contains Tetragon 33 and Tracee 19. It is reconstructed from census25's 48 xframe52-owned requests plus post-fg2gAp, post-vGBOlO, post-3EJcuD and post-g3rXmG. Census25 associates those four with copyhelper51 and xlimit16. The live verdict index had no retained x86 acceptance for any of these 52 request identities at dispatch. All 52 were therefore queued. Cohort.json preserves the exact census rows and native request rows.

| Scope | Application | Accepted before -> after | Total |
| --- | --- | --- | --- |
| Named cohort | Tetragon | 0 -> 0 | 33 |
| Named cohort | Tracee | 0 -> 0 | 19 |
| Retained census25 | Tetragon | 68 -> 68 | 116 |
| Retained census25 | Tracee | 132 -> 132 | 165 |

After counts mean retained observations at handoff; generation has produced no new verdict. Programs.tsv lists every named request, retained B/context identity, retained first refusal, candidate source commit and pending generation/frame fields. Earlier verdicts remain with their B. Whole-application figures above retain census25 rather than claiming a new census.

Running PIDs: driver 949353, gen.py 949356; at most three generation workers on CPUs 8-19. The 6 GB address-space limit is scoped to the generation subshell. Guest loads have not started. Run.sh is retained with this receipt.

Expected generation finish: 2026-12-05T18:18:34.986482+00:00. This is an estimate from 52 retained generation durations, divided by three workers (13715 seconds), not a completion observation. Raw outputs: /workspaces/kprog-raw/xframe61/gen/, generation.log, generation.pid, generation.exit and generation.finished. Driver log: /workspaces/kprog-raw/xframe61/run.log. Intermediates: /var/tmp/kprog-tmp/xframe61/.

Worktree created 2026-12-05T14:25:36.142177+00:00, three-hour expiry approximately 2026-12-05T17:25:36.142177+00:00. The estimate exceeds that expiry. Coordinator action is required before expiry to reconcile completed requests and preserve progress under the worktree lifetime rule. Leave running task processes under their existing owner. No drop or land was issued while generation uses the worktree.

Exact next step: inspect generation.exit if present and summarize gen/*/gen.json plus the three active processes; continue from requests.tsv, cohort.json and source-identity.json. For each completed generated object, compare against its cohort.json B_object with coordinator/tools/bsame.py; retain a same result without a load. Start frame extraction from /workspaces/kprog-raw/xframe56/measure.py (ELF executable sections, subprogram symbols, relocations and r10-relative accesses), applying it to the completed current-source objects rather than its old single-object constants. Record each function's frame and maximum call-chain sum after rounding each frame up to 32 bytes; only chains at most 512 bytes qualify for a new load. Populate programs.tsv with the object identity, comparison, frame chain and verdict or first refusal.

For a fitting different B, use worktree kprog/verify/inner_shapes.py and the documented vindex request_context helper; claim with coordinator/tools/vindex.py, stopping on retained exit 0 or busy exit 3. Load only exit-1 reservations using worktree kprog/verify/run_guest.sh in a fresh output directory outside any generation ulimit; record the verification commit actually used (run_guest.sh invokes shared-tree verify_guest.py). Add each new verdict once with its log. Reuse retained-index hits without loading. Log summaries use coordinator/tools/vlog.py. No performance or paper work is part of this refresh.

Remaining work: complete generation, B comparison, rounded frame-chain measurements and eligible first loads. The handoff contains 52 pending rows. Operational boundary: active generation and the worktree-expiry/estimated-finish mismatch above.
