# BCC historical generator bisect point

Run: `/workspaces/kprog-raw/xcensus3/point-e38ac0620c/`, 2026-12-03 UTC. This session generated and loaded each of `post-12BpXc` and `post-hrK7nx` once at historical generator source `e38ac0620c46a28069e54e4dcbd9c1dc45b39d87`. The stock per-program checker accepted both. Each processed 9,941,172 instructions with stack depth 72. `vlog-summary.tsv` contains the one-line summaries obtained before inspecting any checker trace.

| Request | Retained f129a8da51 run | Historical e38ac0620c point |
|---|---|---|
| post-12BpXc | refused, B193, 16,777,217 processed instructions | accepted, 9,941,172 processed instructions |
| post-hrK7nx | refused, B193, 16,777,217 processed instructions | accepted, 9,941,172 processed instructions |

The retained run's refusal is `BPF program is too large. Processed 16777217 insn`. The retained refusal and surrounding branch/register state are in `kprog/results/verify-census-x86/20261203T0600Z/diagnosis.txt`. The introducing commit is now bounded by **e38ac0620c..f129a8da51** for both requests.

Generation used the task worktree at `e0c678616dc8a1dcefbd5347e945d01896bc792e` plus `historical-source.patch`. An empty `git diff e38ac0620c -- kprog/x86 kprog/stock-path kprog/trusted_generation.py kprog/trusted_service.py` verified the historical generation source. The patch covers four files. The historical packet-bounds executable was built in this worktree from its historical source with the existing O3 build command. `tool-sha256.txt` identifies it and native-link. Native-link source has no commits in the original bisect interval. `points.jsonl` records each gen.json, full source identity, tool hashes, object hash and loader JSON/log references. Compiler intermediates were removed by gen.py.

The verification utility used commit `c6db3ef927932077af2c9cbe7b9507c483d222f9`; `verification-tool.txt` records source and loader hashes. Loads used one 3 GiB, 2-vCPU guest on CPUs 8-9 and one loader worker. This session made no production change and started no timing run.

## Census counts

The retained master census stays at 96 accepted / 387 loads: BCC 20/25, Cilium 33/64, Katran 1/1, OTel 6/14, Tetragon 19/116 and Tracee 17/167. Tetragon has one generation error. Baseline counts are 88/388: BCC 19/25, Cilium 33/64, Katran 0/1, OTel 2/14, Tetragon 17/117 and Tracee 17/167. `counts.tsv` records before and after. These historical two-request loads do not update the master census.

The full census, ten accepted transitions, two refused transitions, per-request generation identities and refusal groups remain committed in `kprog/results/verify-census-x86/20261203T0600Z/` at `54f4cc6403360b0940c206fd19d7b3a156b735c2`.

`post-JnVyYp` retains its recorded generation cause: llc-18 object emission from packed MIR exceeded the configured BPF stack size of 4096. Its generation record and exact first compiler diagnostic remain in that census receipt; no new generation was run for it.

## Exact next step

Generate and load both request rows once at historical generator **afcf5a63171e508fc0c4d001bb5fe969e821d492**, using a new task worktree, its own historical packet-bounds build and the current kprog/verify utility. Start from this directory's `requests.tsv`, `historical-source.patch`, `points.jsonl` and raw `point-e38ac0620c/job.sh`. Preserve the next historical source patch and executable hashes. The remaining generation commits are 5703027559, 29ac320f1b, afcf5a6317, 8719a02b79, eecf69fbc4, 525ca3f722 and 3c28c162e4. Continue the bisect from this accepted point and the retained refused endpoint. Then fix forward and check newly generated B for all 25 BCC requests before landing a production change. No runtime or access blocker was observed.
