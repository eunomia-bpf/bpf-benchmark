# arm64 comparison interval preservation

Tetragon named cohort: 0/16 accepted before, 0/16 retained accepted after this session. The two representatives retain their earlier refused verdicts; this session completed zero loads and landed zero production changes.

Candidate 85844b0bf8e5a4ae581b330ec57541e454961f1e restores the nonstack source facts from 6b94e26898 and compares zero-extended unsigned 32-bit operands as 64-bit scalars. The original predicates and branch targets keep their semantics; signed predicates retain their original casts. The identity-preserving move lets the checker propagate a comparison interval to the copied address index. This is a candidate pending the representative results, rather than an acceptance claim.

The frame transformations from atetframe34 are restored as external experimental generation stages. They are not integrated into frame_allocation. Source identities are in candidate-identity.json. The predecessor instruction evidence remains kprog/results/verify-tasks/atetframe37/instruction-evidence.json.

Validation: git diff --check and Python syntax compilation passed. A focused compiler input emitted a 64-bit comparison of a scalar copy followed by addressing with the original scalar. No probe object was loaded. The compiler output is /workspaces/kprog-raw/atetframe38/interval-probe.s.

Background generation PID 175840 runs generate.sh, with two generation workers and the 6 GiB limit scoped to generation only. It proceeds through prepare_ext.py, map_ext.py, frame measurement and bsame comparison. Raw files and logs are in /workspaces/kprog-raw/atetframe38; compiler products are in /var/tmp/kprog-tmp/atetframe38. The worktree remains /var/tmp/kprog-worktrees/kprog-atetframe38 while this job uses it.
