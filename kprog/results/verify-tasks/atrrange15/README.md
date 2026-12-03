# arm64 Tracee range candidate: two additional stock-verifier loads

The inherited generation uses /var/tmp/kprog-worktrees/kprog-atrrange14 at source 56899a5db59f3ddeac148ad62b9465c6124f46a5 plus the retained 50-insertion candidate in kprog/arm64/micro-prog/generate_micro_sim_proofs.py. The exact patch is /workspaces/kprog-raw/atrrange14/candidate.patch, with its SHA-256 in manifest.json. Verification utility commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes landed this step: zero.

Two fresh B completed generation and each received one stock-verifier load on spark1 (spark-9773), KVM guest kernel 7.0.0-rc2+. Guest kernel, native-link and module hashes are recorded in guest.log; inputs and generated B hashes are in manifest.json. The guest exited after both results were written. Earlier candidate verdicts were retained.

| Request | Baseline first refusal | Candidate first refusal | Processed before / after | Generated seconds |
|---|---|---|---|---:|
| post-B0KoCB | B6038, R0 range maximum | B65362, stack write r10-552 size 8 | 3235 / 11995 | 275.1 |
| post-B8AtyB | B5156, R0 range maximum | B58215, stack write r10-584 size 8 | 307671 / 10969 | 132.2 |

post-B0KoCB: B65354 sets w4 to zero. B65362 spills r4 to r10-552; reported stack depth is 496. Object disassembly maps the store to generated C line 2680, LBB_END0_13988. post-B8AtyB: B58211 reloads the config_map value pointer into r4, B58212 writes r2 to r10-104, and B58215 spills r4 to r10-584. Reported stack depth is 416; the store is in LBB_END0_12445, between generated C lines 2328 and 2331. The generated C build products have been removed by generation; retained object line records provide these locations. Register states and nearby branches are in load-diagnostic.json and the request context files. These are B auxiliary-frame refusals; no P-side defect or acceptance of the original range condition is established.

| Application / cohort | Before | After this step |
|---|---|---|
| Tracee two newly loaded requests | 0/2 accepted | 0/2 accepted |
| Tracee 21-request range group | 0/21 baseline | 0 accepted among 4 retained candidate verdicts; 17 pending |
| Tracee application | historical 62/154 accepted with P | application census unmeasured |
| Tetragon, Katran, Cilium, BCC, OTel | retained application baselines | no requests loaded in this step; census unmeasured |

The four retained candidate verdicts are post-RWetOk (predecessor), post-3mXO9a (atrrange14), post-B0KoCB and post-B8AtyB (this step). No gain is measured, so the candidate remains unlanded. Generation continues in its original worktree, launcher 1319539, gen.py 1319542; it was active when this receipt was prepared. Preserve that worktree and source while it runs. Poll /workspaces/kprog-raw/atrrange14/gen.log and generation.rc. Worktree created around 05:37 UTC, TTL around 08:37 UTC on 2026-12-03.

Next: use pending.tsv's 17 requests, collect newly completed generation from /workspaces/kprog-raw/atrrange14/gen, package only those requests, and load each B once in a new phase. Start from prepare.py and load.py; the generation directory argument is ../atrrange14/gen. Exclude ready.tsv and both earlier retained requests from all later packages. Coordinate the three newly observed stack refusals (post-3mXO9a, post-B0KoCB, post-B8AtyB) with the auxiliary-frame continuation; its latest handoff is coordinator/cx/aframe11/result.md. Land through wt.sh only after measured gains with nothing accepted lost; otherwise save/drop before TTL. Timing remains frozen.
