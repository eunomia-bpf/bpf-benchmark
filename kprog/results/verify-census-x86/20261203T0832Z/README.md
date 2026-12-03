# x86 census refresh at d57162001f

Snapshot: 2026-12-03T08:31:21.070654+00:00. Raw run: `/workspaces/kprog-raw/xcensus8/`. Fixed generation source: `d57162001f697cb24a308bca37e10b4653a12d4a`. Verification utility commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. Status: in progress; 114/388 generation records and 117/391 decisions. There are 388 requests with P and three without P.

Every new B is generated from the task worktree. A SHA-256 match with a retained B keeps that B's existing loader verdict; a changed B receives one load attempt in a 3 GiB, 2-vCPU guest with two loader workers on CPUs 8-9. The byte comparison uses the complete generated B object. Generation started with six workers on CPUs 8-19. At 07:57Z the task process groups used 5,372 MiB resident memory, above the 4 GiB task allocation. The generation group was stopped and resumed with two workers; all 111 completed generation records and existing loader outcomes were kept. At 08:17Z the session instruction raised generation to six workers. Group 1586110 was terminated, unfinished attempt logs were preserved under /workspaces/kprog-raw/xcensus9/unfinished-generation/, and generation resumed as group 1621668 with six workers. The 112 completed gen.json records and 112 unique load outcomes were retained. generation-six-workers.json records that transition. The packet-bounds binary is a fixed task copy whose SHA-256 is in `compiler.sha256`. `source_commit` and source diff come from each gen.json; `verify_commit` identifies the utility used by the named loader record, including retained verdicts.

| Application | 12-02 baseline accepted/loaded | 0600Z census accepted/loaded | After previous BCC repair accepted | This snapshot accepted/loaded | Pending | Generation errors | Byte-identical inherited | New loads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bcc | 19/25 | 20/25 | 22 | 24/25 | 0 | 0 | 0 | 25 |
| cilium | 33/64 | 33/64 | 33 | 38/64 | 0 | 0 | 0 | 64 |
| katran | 0/1 | 1/1 | 1 | 0/1 | 0 | 0 | 0 | 1 |
| otel | 2/14 | 6/14 | 6 | 5/14 | 0 | 0 | 0 | 14 |
| tetragon | 17/117 | 19/116 | 19 | 6/10 | 107 | 0 | 0 | 10 |
| tracee | 17/167 | 17/167 | 17 | 0/0 | 167 | 0 | 0 | 0 |
| Total | 88/388 | 96/387 | 98 | 73/114 | 274 | 0 | 0 | 114 |

Retained ledger with completed outcomes applied (each pending program keeps its source-specific retained record):

| Application | Accepted / loaded |
|---|---:|
| bcc | 24/25 |
| cilium | 38/64 |
| katran | 0/1 |
| otel | 5/14 |
| tetragon | 23/116 |
| tracee | 17/167 |
| Total | 107/387 |

The snapshot table reports completed outcomes. The retained-ledger table also carries forward the named earlier results for pending programs. Pending requests have no current census verdict.

## Transitions

Comparison 20261202-baseline:

- refused to accepted: bcc `post-9830Es`, bcc `post-ISfYZl`, bcc `post-MYuEid`, bcc `post-U4xewU`, bcc `post-pE4Jx8`, cilium `post-dCOhmA`, cilium `post-dJeNq5`, cilium `post-ifooDe`, cilium `post-mUHv5U`, cilium `post-tH0EJj`, otel `post-PEKabK`, otel `post-kGVjUk`, otel `post-rt7zhn`, tetragon `post-4ZAYYD`, tetragon `post-5b4fQ1`, tetragon `post-5eV9O9`, tetragon `post-7Gj4VU`.
- accepted to refused: none among completed outcomes.

Comparison 20261203T0600Z:

- refused to accepted: bcc `post-12BpXc`, bcc `post-9830Es`, bcc `post-U4xewU`, bcc `post-hrK7nx`, cilium `post-dCOhmA`, cilium `post-dJeNq5`, cilium `post-ifooDe`, cilium `post-mUHv5U`, cilium `post-tH0EJj`, otel `post-PEKabK`, otel `post-kGVjUk`, otel `post-rt7zhn`, tetragon `post-4ZAYYD`, tetragon `post-5b4fQ1`, tetragon `post-5eV9O9`, tetragon `post-7Gj4VU`.
- accepted to refused: katran `post-nviD7W`, otel `post-VDKo39`, otel `post-dvpaJS`, otel `post-xJn0TD`, otel `post-zTl1tu`.

Comparison after-xcensus6:

- refused to accepted: bcc `post-9830Es`, bcc `post-U4xewU`, cilium `post-dCOhmA`, cilium `post-dJeNq5`, cilium `post-ifooDe`, cilium `post-mUHv5U`, cilium `post-tH0EJj`, otel `post-PEKabK`, otel `post-kGVjUk`, otel `post-rt7zhn`, tetragon `post-4ZAYYD`, tetragon `post-5b4fQ1`, tetragon `post-5eV9O9`, tetragon `post-7Gj4VU`.
- accepted to refused: katran `post-nviD7W`, otel `post-VDKo39`, otel `post-dvpaJS`, otel `post-xJn0TD`, otel `post-zTl1tu`.

## Previous regression and generation evidence

`5703027559f9294c387e51a8d321792429d81815` introduced the two BCC losses, `post-12BpXc` and `post-hrK7nx`; `9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3` repaired them. Receipt `560e2f4cb7f21dccd5624697df549aa3799078a2`, `kprog/results/verify-tasks/xcensus6/`, records both newly generated repaired programs accepted, 6,822 processed each, and 22/25 BCC accepted with zero losses among the previous 20 accepted.

The 0600Z census records `post-JnVyYp` failing during llc-18 object emission of packed MIR because the configured 4096-byte BPF stack limit was exceeded. That retained generation error has no loader verdict. This refresh records its new generation outcome independently in `verdicts.tsv` when generation ends.

## Evidence and continuation

`verdicts.tsv` has all 391 requests, generation identities, exact B hashes, loader paths, first checker messages, B index, processed instructions, and both baseline statuses. `generation.jsonl` preserves completed gen.json files. `transitions.tsv` includes status changes against both requested references and the preceding BCC repair. `groups.md` groups first refusals and generation errors. The first view of every new verifier log is the one-line `vlog.py` summary retained in the raw run and `vlog-summary.tsv`.

New accepted-to-refused requests compared with the retained census after the BCC repair: post-nviD7W, post-VDKo39, post-dvpaJS, post-xJn0TD, post-zTl1tu.

Next: poll the existing generation and loader processes using `generation.pid`, `loads.pid`, `generation.log`, and `loads.log`; keep the current task worktree until those jobs finish. Then run `/workspaces/kprog-raw/xcensus8/prepare-receipt.py` once, inspect complete counts and transitions, isolate only new accepted-to-refused requests, and commit the final census receipt. Generation source and loader jobs remain the existing run.

## Session continuation

The five new losses post-nviD7W, post-VDKo39, post-dvpaJS, post-xJn0TD and post-zTl1tu are assigned to the separate xregress task; its prompt names their historical isolation and fix-forward work. The source-specific census keeps their current checker decisions. The original BCC pair remains accepted in this fixed-source census.

The preceding checkpoint is 7c3c53235eb335d52455551c55e0d4e4204802c9. xcensus7-partial/ preserves its 174 completed generations and 173 loads, with the preceding stopped-run evidence. The present refresh uses its existing generation output and loader, without loading a completed B again.

## Short-session checkpoint

This session runs from about 08:15Z to 08:33Z. The fixed-source census remains in progress: 114 unique loads, 73 accepted, 41 refused and 274 pending. No completed B was loaded again. No production source changed in this session.

Exact next step: run `python3 /workspaces/kprog-raw/xcensus8/status.py` and read `generation.log`, `loads.log`, `generation.rc` and `loads.complete` under that raw directory. Keep generation group 1621668 (six workers) and loader group 1561812; current pid files are generation.pid and loads.pid. Their fixed worktree is /var/tmp/kprog-worktrees/kprog-xcensus8, source d57162001f697cb24a308bca37e10b4653a12d4a, created 07:46Z and due to expire about 10:46Z. Do not remove it while generation uses it. After completion, run /workspaces/kprog-raw/xcensus9/prepare-receipt.py, inspect counts.tsv and transitions.tsv, commit a separate final receipt, then drop the unchanged worktree with wt.sh. The fresh post-JnVyYp generation is still pending; its preceding llc-18 4096-byte stack-limit cause is retained above. No access failure is present.
