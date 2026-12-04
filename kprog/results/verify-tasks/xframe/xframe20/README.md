# Completed x86 compact-frame pilot verdicts

All five compact5 pilots generated B and received one first stock-checker load each. All five were refused. The candidate supplies zero acceptance gains and refuses the historically accepted post-Gx6qG2, so it was saved and dropped. Production changes landed: zero. The saved candidate changes three headers, 67 additions and 8 deletions. No remaining-cohort generation was started after this failed pilot comparison.

## Acceptance provenance

The accepted post-Gx6qG2 B is the retained `verify-fix-scalar20-context-20261202` B, corresponding to landed generator commit `e38ac0620c46a28069e54e4dcbd9c1dc45b39d87`; it processed 2,750,339 instructions with stack depth 384. The [context-chain receipt](../../xctxchain/README.md) binds its native hash and candidate source blobs to that landed commit. `acceptance-lineage.json` records that association and hashes the existing receipt. Compact2 refused post-Gx6qG2 at B320046 (`R0 !read_ok`); compact4 refused it at B211092 (`R3 invalid mem access 'map_value_or_null'`); compact5 refused it at B181016 with the same checker message. These completed candidate loads provide no accepted version to land. The retained accepted B was not loaded again.

## Completed compact5 verdicts

| Request | Verdict | First B instruction | Checker's refusal | Processed instructions | Reported stack depth |
|---|---|---:|---|---:|---:|
| post-EFJCpH | refused | 486813 | BPF program is too large | 16777217 | 408 |
| post-Gx6qG2 | refused | 181016 | R3 invalid mem access 'map_value_or_null' | 29862 | 440 |
| post-MtIuQx | refused | 48 | invalid write to stack R10 off=-520 size=8 | 49 | 512 |
| post-cFmuAG | refused | 48 | invalid write to stack R10 off=-520 size=8 | 49 | 512 |
| post-JnVyYp | refused | 1 | invalid write to stack R10 off=-608 size=8 | 2 | 0 |

A reported stack depth ends where the checker stopped; it does not give the complete allocated frame for an early refusal. `frame-objects.tsv` records the MIR object counts and byte sums: post-EFJCpH 408 bytes, post-Gx6qG2 456, post-MtIuQx 579, post-cFmuAG 595 and post-JnVyYp 604 after packing. These are object-byte sums, not final frame-layout sizes. Post-JnVyYp completed generation rather than stopping at llc's 4096-byte limit.

Each generated B was compared with retained objects by `bsame.py`; each was different. Each shared-index lookup missed before its first load, and each completed load was added. `indexed-verdicts.json` records one matching indexed load per B/context key. The verification-tool revision was `508fd438b146880fc4b7de0b44b8087745cb7257`; loader-source hashes were unchanged around each load. Generation used worktree base `fc1c506f7228f32c1619bd483994c2153c601a00` plus candidate patch SHA-256 `e0638ce64947d56bdb06a3cc25f21d0f035a7dd652aa994dc394deaed4300931`. `source-check.json` records the matching generation source hashes. Both generation and loading completed with their own zero completion sentinels; the loader JSON and verifier logs above supply the actual refused verdicts.

## Named-cohort counts

The existing requests comprise 60 unique programs: Tetragon 51 and Tracee 9. The 14 xsleep requests are already members. The table keeps historical accepted verdicts as required and records no landed change. It is a named-cohort view; application-wide current-master totals belong to the coordinator census. The candidate's post-Gx6qG2 refusal is recorded separately above and is the acceptance-preservation blocker.

| Application | Named | Retained before accepted / refused / generation errors | Landed after accepted / refused / generation errors | Compact5 fresh accepted / refused / generation errors |
|---|---:|---|---|---|
| Tetragon | 51 | 14 / 36 / 1 | 14 / 36 / 1 | 0 / 3 / 0 |
| Tracee | 9 | 0 / 9 / 0 | 0 / 9 / 0 | 0 / 2 / 0 |

`programs.tsv` contains all 60 requests, the latest retained census refusal or generation outcome, historical-acceptance provenance, and each selected candidate verdict. The other 55 have no compact5 generation or load in this task. `evidence.tar.gz` retains the candidate patches, source hashes, comparison/context records, first-load outputs, generation records and earlier candidate evidence. Raw B objects remain at `/workspaces/kprog-raw/xframe17/compact5/gen/`; this continuation's reports are under `/workspaces/kprog-raw/xframe19/`.

The worktree was saved to `/workspaces/kprog-raw/worktrees-saved/kprog-xframe-20261204T005713Z/` and removed at 00:57Z. Its saved patch hash matches the evaluated compact5 patch. No task generation, load or frame-observer processes remain. No timing run was performed. [result.md](result.md) gives the next step and starting files.
