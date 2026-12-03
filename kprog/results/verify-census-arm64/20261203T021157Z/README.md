# arm64 per-program census checkpoint

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `67d5362309fe9886ca6ae5cec97999dab86e228b`.
UTC: 2026-12-03T02:12:05.469446+00:00.

165 per-program stock-checker loads, 119 accepted, 46 refused, 160 pending, 0 generation errors. The baseline is `kprog/results/verify-baseline-arm64-20261202` (148/325 accepted).

| Application | Baseline accepted / with P | Census accepted / loaded | Pending |
|---|---:|---:|---:|
| bcc | 22/23 | 23/23 | 0 |
| cilium | 10/27 | 11/15 | 12 |
| katran | 1/1 | 1/1 | 0 |
| otel | 4/6 | 4/5 | 1 |
| tetragon | 49/114 | 34/71 | 43 |
| tracee | 62/154 | 46/50 | 104 |
| total | 148/325 | 119/165 | 160 |

Turned programs: 5 refused-to-accepted; 2 accepted-to-refused. `transitions.tsv` records every change and its retained patch/verdict attribution.

`verdicts.tsv` records every request with P. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each request receives one stock-checker load. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.

Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.

Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.

Commit attribution remains open for: `arm64_qemu_corpus_19700101_000003_297251-post-Z1F4cY`, `arm64_qemu_corpus_19700101_000003_297251-post-jWjzAG`.

Each accepted-to-refused program is a separate follow-up problem:
- `arm64_qemu_corpus_19700101_000003_297251-post-Z1F4cY` / `tail_ipv4_ct_ingress`: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-jWjzAG` / `cil_lxc_policy`: R2 invalid mem access 'scalar'

Content-manifest reference: `67d5362309fe9886ca6ae5cec97999dab86e228b`. Matching generated artifacts: 13; artifacts generated from earlier source content: 152; not generated: 160.
