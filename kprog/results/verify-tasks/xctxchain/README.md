# Tetragon context-chain closure

The 14 `generic_kprobe_actions` requests identified by vfscalar17 are accepted
in the retained per-program run `verify-fix-scalar20-context-20261202` at
landed generator commit `e38ac0620c46a28069e54e4dcbd9c1dc45b39d87`. `programs.tsv` binds
each before/after verdict to its P hash, B hash, generation record, verdict
record and full verifier log. All 14 native hashes match vfscalar17.

| Application | View | Accepted before | Accepted after | Requests |
|---|---|---:|---:|---:|
| Tetragon | Context-chain requests | 0 | 14 | 14 |
| Tetragon | Affected stage | 0 | 1 | 1 |
| Tetragon | Application stage | 18 | 34 | 116 |
| Tetragon | Combined stages | 18 | 35 | 117 |

These views use the retained run's affected and application records.
The application-stage figures are those of its 116 requests; the combined
view includes the separately loaded affected request. The affected request
is `post-9QcPeN`. The 18 earlier accepted requests remain accepted in that run.

The retained generation base is `e2bca3af99ade7822703928834fe928e5c8c7174` plus the
committed candidate patch. `source-files.tsv` matches all three candidate
postimage blob IDs to `e38ac0620c46a28069e54e4dcbd9c1dc45b39d87`. The recorded
verification-tool commit is `270188eed92fbcc3152e253a90ba61b86371f2b1`. The
existing [application receipt](../../verify-fix-20261202/vfscalar20/application-commit/README.md)
and its two verdict JSON files supply these counts.

The vfscalar17 inventory also contains 14 `generic_kprobe_process_event`
requests with its native-task-address classification and 17 filter-argument
requests assigned to the frame dependency. This closure covers the 14
context-representation requests. Other applications have no measurement in
this task.

This task adds records only. It consumes the preserved per-program verdicts.
Its three worktree generation preflights stopped before producing B; their
error records remain under `/workspaces/kprog-raw/xctxchain/gen`, `gen-base`
and `gen-source`. The temporary worktree is removed after evidence packaging.

Next: the coordinator's current-master census supplies subsequent per-program
verdicts. The context-chain task has no outstanding production change.
