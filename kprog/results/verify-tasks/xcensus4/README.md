# BCC refused historical generator bisect point

Run: `/workspaces/kprog-raw/xcensus4/point-afcf5a6317/`, 2026-12-03 UTC. Each of `post-12BpXc` and `post-hrK7nx` was newly generated at historical source `afcf5a63171e508fc0c4d001bb5fe969e821d492` and loaded once. The one-line verifier summaries were read before the short register/branch excerpts in `diagnosis.txt`.

| Request | Previous e38ac0620c point | New afcf5a6317 point |
|---|---|---|
| post-12BpXc | accepted, 9,941,172 processed, stack 72 | refused, B193, 16,777,217 processed, stack 48 |
| post-hrK7nx | accepted, 9,941,172 processed, stack 72 | refused, B193, 16,777,217 processed, stack 48 |

Both new refusals state `BPF program is too large. Processed 16777217 insn`. The retained f129a8da51 endpoint has the same first refusal and B index. The narrowed interval for both requests is **e38ac0620c..afcf5a6317**. Its generation commits are 5703027559, 29ac320f1b and afcf5a6317. The exact introducing commit remains to be determined.

Generation used task worktree HEAD `6c1d2e1d5a673a9d0cbe5d8eba158b7b66a003d8` plus `historical-source.patch`. An empty `git diff afcf5a6317 -- kprog/x86 kprog/stock-path kprog/trusted_generation.py kprog/trusted_service.py` established equality to the historical generation source. The two-file patch is retained. A matching packet-bounds binary was built inside the task worktree using its historical source. `tool-sha256.txt` identifies both generation tools; `points.jsonl` records each source identity, object hash, gen.json and loader JSON/log hash. `job.sh` records the build, generation and load commands. Raw logs and objects remain on the PVC.

Verification used kprog/verify commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`; source hashes and the verification tree are retained. Loads ran serially inside one 3 GiB, 2-vCPU guest on CPUs 8-9. This session completed one historical point and made no production change.

## Census counts

Retained master census before and after: BCC 20/25 -> 20/25; Cilium 33/64 -> 33/64; Katran 1/1 -> 1/1; OTel 6/14 -> 6/14; Tetragon 19/116 -> 19/116 plus one generation error; Tracee 17/167 -> 17/167. Total 96/387 -> 96/387. Historical-point accepted count: 0/2. These historical loads do not update the master census. Baseline counts remain in `counts.tsv`.

The complete census, ten accepted transitions, two refused transitions, per-request source identities and refusal groups remain at `kprog/results/verify-census-x86/20261203T0600Z/`, receipt commit `54f4cc6403360b0940c206fd19d7b3a156b735c2`. `post-JnVyYp` retains the recorded generation cause there: llc-18 object emission from packed MIR exceeded the configured 4096-byte BPF stack limit. It was not regenerated in this session.

## Exact next step

In the next task worktree, newly generate and load the two rows in `requests.tsv` once at **29ac320f1b387636c9d780345fcfc464bb9d09eb**. Start from this receipt's `requests.tsv`, `historical-source.patch`, `points.jsonl` and `job.sh`. Restore the generation source to that historical commit and build its matching packet-bounds in the new worktree; keep the current verification utility. If accepted, the introducing commit is afcf5a6317; if refused, test 5703027559 next. After isolating the introducing commit, fix forward on master and check newly generated B for all 25 BCC requests before landing. No runtime or access blocker was observed.
