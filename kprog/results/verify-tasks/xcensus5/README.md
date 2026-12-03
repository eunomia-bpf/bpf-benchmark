# BCC historical generator point 29ac320f1b

Run: `/workspaces/kprog-raw/xcensus5/point-29ac320f1b/`, 2026-12-03 UTC.
Each request was newly generated at historical generation source `29ac320f1b387636c9d780345fcfc464bb9d09eb` and loaded once. One-line verifier summaries were read before the register/branch excerpts retained in `diagnosis.txt`.

| Request | Prior accepted point e38ac0620c | New point 29ac320f1b |
|---|---|---|
| post-12BpXc | accepted, 9,941,172 processed, stack 72 | refused, B188, 16,777,217 processed, stack 40 |
| post-hrK7nx | accepted, 9,941,172 processed, stack 72 | refused, B188, 16,777,217 processed, stack 40 |

Both first refusals state `BPF program is too large. Processed 16777217 insn`. Each reports max_states_per_insn 91, total_states 837954, peak_states 798. In the short excerpt, B175-B178 derives a pointer into the stack arena and subtracts the arena end; R9 becomes `scalar()`. B179-B183 derives an auxiliary-cell index and branches on it. At the retained loop iteration R8 is 219 and R6 has arena offset 259, while the difference has no bounded scalar range after B178. B186-B188 updates a packed auxiliary tag word before the instruction-processing limit is reached. The introducing commit remains to be isolated.

The interval for both requests is now **e38ac0620c..29ac320f1b**. The remaining generation commits are `5703027559f9294c387e51a8d321792429d81815` (retain auxiliary stack cells at possible native read offsets) and `29ac320f1b387636c9d780345fcfc464bb9d09eb` (allow local-value optimization of auxiliary stack type tags). The later stack-base addition commit afcf5a6317 is outside this narrowed interval.

Generation used task worktree HEAD `0e4cb890dc332e0e649a385c5fa6d743aaf4d903` plus the retained two-file `historical-source.patch`. An empty `git diff 29ac320f1b -- kprog/x86 kprog/stock-path kprog/trusted_generation.py kprog/trusted_service.py` established equality to that historical generation source. A matching packet-bounds was built inside the worktree. `tool-sha256.txt` identifies the generation binaries; `points.jsonl` records gen.json, source identity, B hash, loader JSON and log hashes.

Verification utility commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The worktree verification source hashes before the run match the shared verification sources after the run; run_guest.sh invokes the shared verify_guest.py. Loads ran serially in one 3 GiB, 2-vCPU guest on CPUs 8-9. `job.sh` records commands. This session completed one historical point and made no production change.

## Counts

Retained master census before -> after: BCC 20/25 -> 20/25; Cilium 33/64 -> 33/64; Katran 1/1 -> 1/1; OTel 6/14 -> 6/14; Tetragon 19/116 -> 19/116 plus one generation error; Tracee 17/167 -> 17/167. Total 96/387 -> 96/387. Historical point: 0/2 accepted. Historical results do not update the master census. Baseline and retained counts are preserved in counts.tsv.

The complete census, ten refused-to-accepted transitions, two accepted-to-refused transitions, source identities and refusal groups remain in `kprog/results/verify-census-x86/20261203T0600Z/`, commit `54f4cc6403360b0940c206fd19d7b3a156b735c2`. post-JnVyYp retains its recorded generation cause: llc-18 object emission from packed MIR exceeded the configured 4096-byte BPF stack limit. It was not regenerated here.

## Exact next step

Create the next task worktree and generate/load the two rows in requests.tsv once at **5703027559f9294c387e51a8d321792429d81815**. Start from this receipt's requests.tsv, historical-source.patch, points.jsonl and job.sh. Restore historical generation sources in the new worktree, build matching packet-bounds, and keep the current verification utility. If both are accepted, 29ac320f1b introduced both losses; if both are refused, 5703027559 introduced them. If they differ, record each request separately. Then fix forward on master and check newly generated B for all 25 BCC requests before landing. No runtime or access blocker was observed. The session ends at the requested one-point boundary.
