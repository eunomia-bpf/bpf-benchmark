# x86 census refresh at ad7187ab88

Snapshot: 2026-12-03T07:47:14.712417+00:00. Raw run: `/workspaces/kprog-raw/xcensus7/`. Fixed generation source: `ad7187ab885bb6af0b451764251699956540106b`. Verification utility commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Status: in progress; 174/388 generation records and 176/391 decisions. There are 388 requests with P and three without P.

Every new B is generated from the task worktree. A SHA-256 match with a retained B keeps that B's existing loader verdict; a changed B receives one load attempt in a 3 GiB, 2-vCPU guest with two loader workers on CPUs 8-9. The byte comparison uses the complete generated B object. Generation has six workers, each with a 6 GiB virtual-memory ceiling, on CPUs 8-19. The packet-bounds binary is a fixed task copy whose SHA-256 is in `compiler.sha256`. `source_commit` and source diff come from each gen.json; `verify_commit` identifies the utility used by the named loader record, including retained verdicts.

| Application | 12-02 baseline accepted/loaded | 0600Z census accepted/loaded | After previous BCC repair accepted | This snapshot accepted/loaded | Pending | Generation errors | Byte-identical inherited | New loads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bcc | 19/25 | 20/25 | 22 | 0/0 | 25 | 0 | 0 | 0 |
| cilium | 33/64 | 33/64 | 33 | 0/0 | 64 | 0 | 0 | 0 |
| katran | 0/1 | 1/1 | 1 | 0/0 | 1 | 0 | 0 | 0 |
| otel | 2/14 | 6/14 | 6 | 7/14 | 0 | 0 | 0 | 14 |
| tetragon | 17/117 | 19/116 | 19 | 0/0 | 117 | 0 | 0 | 0 |
| tracee | 17/167 | 17/167 | 17 | 17/159 | 8 | 0 | 0 | 159 |
| Total | 88/388 | 96/387 | 98 | 24/173 | 215 | 0 | 0 | 173 |

Retained ledger with completed outcomes applied (each pending program keeps its source-specific retained record):

| Application | Accepted / loaded |
|---|---:|
| bcc | 22/25 |
| cilium | 33/64 |
| katran | 1/1 |
| otel | 7/14 |
| tetragon | 19/116 |
| tracee | 17/167 |
| Total | 99/387 |

The snapshot table reports completed outcomes. The retained-ledger table also carries forward the named earlier results for pending programs. Pending requests have no current census verdict.

## Transitions

Comparison 20261202-baseline:

- refused to accepted: otel `post-PGLO7u`, otel `post-VDKo39`, otel `post-dvpaJS`, otel `post-xJn0TD`, otel `post-zTl1tu`.
- accepted to refused: none among completed outcomes.

Comparison 20261203T0600Z:

- refused to accepted: otel `post-PGLO7u`.
- accepted to refused: none among completed outcomes.

Comparison after-xcensus6:

- refused to accepted: otel `post-PGLO7u`.
- accepted to refused: none among completed outcomes.

## Previous regression and generation evidence

`5703027559f9294c387e51a8d321792429d81815` introduced the two BCC losses, `post-12BpXc` and `post-hrK7nx`; `9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3` repaired them. Receipt `560e2f4cb7f21dccd5624697df549aa3799078a2`, `kprog/results/verify-tasks/xcensus6/`, records both newly generated repaired programs accepted, 6,822 processed each, and 22/25 BCC accepted with zero losses among the previous 20 accepted.

The 0600Z census records `post-JnVyYp` failing during llc-18 object emission of packed MIR because the configured 4096-byte BPF stack limit was exceeded. That retained generation error has no loader verdict. This refresh records its new generation outcome independently in `verdicts.tsv` when generation ends.

## Evidence and continuation

`verdicts.tsv` has all 391 requests, generation identities, exact B hashes, loader paths, first checker messages, B index, processed instructions, and both baseline statuses. `generation.jsonl` preserves completed gen.json files. `transitions.tsv` includes status changes against both requested references and the preceding BCC repair. `groups.md` groups first refusals and generation errors. The first view of every new verifier log is the one-line `vlog.py` summary retained in the raw run and `vlog-summary.tsv`.

New accepted-to-refused requests compared with the retained census after the BCC repair: none among completed outcomes.

Next: poll the existing generation and loader processes using `generation.pid`, `loads.pid`, `generation.log`, and `loads.log`; keep the current task worktree until those jobs finish. Then run `/workspaces/kprog-raw/xcensus7/prepare-receipt.py` once, inspect complete counts and transitions, isolate only new accepted-to-refused requests, and commit the final census receipt. Generation source and loader jobs remain the existing run.

The generator group 1449863 and loader watcher group 1467336 were stopped at 2026-12-03T07:46Z for the requested refresh. All 174 completed generation records and 173 completed loader outcomes remain in the original raw run; this is a partial record at ad7187ab885bb6af0b451764251699956540106b. The retired worktree was saved and dropped.
