# arm64 master per-program census

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
UTC: 2026-12-03T01:56:32.293432+00:00.

150 per-program stock-checker loads, 111 accepted, 39 refused, 175 pending, 0 generation errors. The baseline is `kprog/results/verify-baseline-arm64-20261202` (148/325 accepted).

| Application | Baseline accepted / with P | Census accepted / loaded | Pending |
|---|---:|---:|---:|
| bcc | 22/23 | 23/23 | 0 |
| cilium | 10/27 | 9/10 | 17 |
| katran | 1/1 | 1/1 | 0 |
| otel | 4/6 | 2/3 | 3 |
| tetragon | 49/114 | 34/69 | 45 |
| tracee | 62/154 | 42/44 | 110 |
| total | 148/325 | 111/150 | 175 |

Turned programs: 3 refused-to-accepted; 0 accepted-to-refused. `transitions.tsv` lists both transition directions. Only accepted-to-refused transitions require generator-commit attribution; refused-to-accepted programs are listed without bisect or confirmation loads.

`verdicts.tsv` records every request with P. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each completed request has its retained per-program stock-checker result. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.

Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.

Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.

Content-manifest reference: `7af777daa2130dff6b77289e410a0e3e1cdbb473`. Matching generated artifacts: 74; artifacts generated from earlier source content: 78; not generated: 173.
