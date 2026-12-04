# atetframe4 result

Completed the frame-cause alternative. Tetragon named cohort accepted 0/16 before and 0/16 after; sixteen retained refused observations. Zero loads and zero claims. Both representatives remain 664 B with saved candidate 4e8bb405a5, versus 664 B at 4046a32205.

Saved commits: a48b988f9f (cherry-pick of 4046a32205) and 4e8bb405a5. Saved worktree patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe4-20261204T191858Z. No candidate landed.

The deepest four-byte copies are slot 512 <- 500 (post-JJoagQ) and slot 517 <- 505 (post-BZEDvA), at -664. Each has four store sites; each site has 225 reaching stores: 193 values of 1 and 32 values of 0. frame-evidence.json, reaching-values.json and /workspaces/kprog-raw/atetframe4/reaching-flag-origins-*.json provide exact evidence. The driver retained two generation attempts per representative after the commit changed source identity during the first pass; bsame.py reports the same B across attempts. The clean second pass is at 4e8bb405a5; each representative differs from retained 4046a32205 B.

Exact next step: reduce the scalar release-condition storage/lifetimes at the dynamic-SP helper paths 0x1444 / 0x1494. Start from saved 4046a32205, kprog/arm64/micro-prog/generate_micro_sim_proofs.py, kprog/arm64/arm64_sim_local_bpf.h and kprog/verifier_shaping.py, with this receipt's frame-evidence.json and reaching-values.json plus captured machine/C/bitcode products in /var/tmp/kprog-tmp/atetframe4/position-captured/. Preserve architectural bytes and full pointers. Generate the two still-unaccepted representatives and compare B; load a changed representative only after its frame fits 512 B and the shared claim protocol permits its first load. Continue the fourteen after representative gains.

Blocker: both candidate frames exceed 512 B; zero named acceptance gains. Background jobs: none. No pending PID or expected finish time. Worktree saved and removed.
