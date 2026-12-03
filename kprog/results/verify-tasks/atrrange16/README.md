# arm64 Tracee range candidate: next two stock-verifier loads

The existing generation runs in /var/tmp/kprog-worktrees/kprog-atrrange14 at source 56899a5db59f3ddeac148ad62b9465c6124f46a5 plus the retained 50-insertion candidate in kprog/arm64/micro-prog/generate_micro_sim_proofs.py. The exact patch is /workspaces/kprog-raw/atrrange14/candidate.patch; manifest.json records its SHA-256 and the input hashes. Verification utility commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes landed this step: zero.

Two fresh B were each loaded once on spark1 (spark-9773), in a KVM guest with kernel 7.0.0-rc2+. guest.log records kernel, native-link and module hashes. The guest exited after both results were written. This step started from atrrange15/pending.tsv and retained the prior verdicts.

| Request | Baseline first refusal | Candidate first refusal | Processed before / after | Generated seconds |
|---|---|---|---|---:|
| post-BaOvv0 | B16982, R0 range maximum | B63590, stack write r10-640 size 8 | 28136 / 11832 | 255.0 |
| post-FALQqL | B5801, R1 range maximum | B63293, stack write r10-664 size 8 | 139653 / 11769 | 138.6 |

post-BaOvv0: B63589 copies scalar r9 to r2; B63590 spills r2 to r10-640. Reported stack depth is 480. Object disassembly places the store in LBB_END0_13426 at generated C line 2476. post-FALQqL: B63286 loads the task_info_map value pointer into r1; B63293 spills r1 to r10-664. Reported stack depth is 440. The store is in LBB_END0_13351 between generated C lines 2331 and 2334. The register states, branches and object line records are retained in load-diagnostic.json and request context files. Both first refusals are B auxiliary-frame stack writes. No P-side defect or acceptance of the original range condition is established.

| Application / cohort | Before | After this step |
|---|---|---|
| Tracee two newly loaded requests | 0/2 accepted | 0/2 accepted |
| Tracee 21-request range group | 0/21 baseline; 0/4 retained candidate verdicts | 0/6 retained candidate verdicts; 15 pending |
| Tracee application | historical 62/154 accepted with P | application census unmeasured |
| Tetragon, Katran, Cilium, BCC, OTel | no requests in this step | no requests loaded; application census unmeasured |

The six retained candidate verdicts are post-RWetOk, post-3mXO9a, post-B0KoCB, post-B8AtyB, post-BaOvv0 and post-FALQqL. With zero measured gains the candidate remains unlanded. Its source and active generation were preserved. At receipt preparation gen.py PID 1319542 was active; launcher PID 1319539. The next request post-HjFXMH had completed generation. Worktree TTL is around 08:37 UTC on 2026-12-03.

Next: select newly completed requests from this pending.tsv (15) against /workspaces/kprog-raw/atrrange14/gen, starting with post-HjFXMH; adapt prepare.py and load.py to a fresh task directory and use generation argument ../atrrange14/gen. Load each newly generated B once. Give the two stack diagnoses to the aframe12 continuation, with load-diagnostic.json and the object/context files as starting points. Preserve the existing source during generation, poll gen.log and generation.rc, and land through wt.sh only after measured gains with nothing accepted lost. Otherwise save/drop before TTL. No timing runs were made.
