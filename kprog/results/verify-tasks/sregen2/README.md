# Regeneration completion

Snapshot 2026-12-05T15:45:00.164597+00:00. Generation and verification-tool source: e5269a26719876276a0d0706dac846c272e3fd10. All 58 B identities and comparisons are recorded. Current states: {'refused': 49, 'changed-B-chain-over-512': 9}. This continuation performed 14 x86 checker loads and two arm64 checker loads. Thirteen arm64 aliases reused those two indexed verdicts. The nine arm64 Tracee B have a conservative rounded frame-chain upper bound of 544 bytes; they received no checker load and retain their previous B refusals separately. A frame upper bound is preflight evidence, not a new stock-checker verdict. 46 changed-B first-refusal message/index pairs differ from the retained previous B; programs.tsv keeps both pairs and the census pair.

The first arm64 packaging attempt ended before analysis with a missing simulator-object path. Its two load-error records remain under /workspaces/kprog-raw/sregen2/results/sregen2-000/. After the original absolute object paths were included, the same two outstanding claims were completed under sregen2-001 with one checker load per distinct B/context. No checker verdict was repeated. Identity manifests verify the transferred inputs, kernel image, verify-b binary, verify_guest.py and returned files. The actual ARM kernel image SHA256 is 0977c4b227eaacd85b5a1b58f7eb586d2858670210a1485831e374e806887265. x86 loads used the worktree verification tool after checking its bytes matched the shared tool.

Per-application retained counts in application-counts.tsv are unchanged. Prior B verdicts remain attached to their B and commit. Source changes: zero production lines, zero test lines. Timing runs: zero.

| Architecture | Application | Accepted before/after | Refused before/after | Named | Current verdicts | Frame preflight only |
|---|---|---:|---:|---:|---:|---:|
| arm64 | bcc | 23/23 | 0/0 | 0 | 0 | 0 |
| arm64 | cilium | 27/27 | 0/0 | 0 | 0 | 0 |
| arm64 | katran | 1/1 | 0/0 | 0 | 0 | 0 |
| arm64 | otel | 6/6 | 0/0 | 0 | 0 | 0 |
| arm64 | tetragon | 66/66 | 48/48 | 15 | 15 | 0 |
| arm64 | tracee | 120/120 | 34/34 | 9 | 0 | 9 |
| x86 | bcc | 25/25 | 0/0 | 0 | 0 | 0 |
| x86 | cilium | 59/59 | 5/5 | 5 | 5 | 0 |
| x86 | katran | 1/1 | 0/0 | 0 | 0 | 0 |
| x86 | otel | 13/13 | 1/1 | 1 | 1 | 0 |
| x86 | tetragon | 68/68 | 48/48 | 15 | 15 | 0 |
| x86 | tracee | 132/132 | 33/33 | 13 | 13 | 0 |

The named regeneration/load step is complete. Next compiler tasks may start from sregen1/programs.tsv: 49 current-source requests have indexed refusals; nine arm64 Tracee requests have a 544-byte rounded frame-chain upper bound and need frame lowering before their next B is loaded. Use each request's recorded current/previous B and first-refusal pair. No source patch is proposed by this task.

The per-request evidence is ../sregen1/programs.tsv and ../sregen1/records.json.gz. Raw continuation scripts and Spark manifests are retained in evidence.tar.gz.
