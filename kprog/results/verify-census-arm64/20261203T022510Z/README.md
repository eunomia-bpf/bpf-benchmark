# arm64 master per-program census

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `f9f2e5db301a8055d11d93c2fb0db6b9799ae3fa`.
UTC: 2026-12-03T02:25:14.194795+00:00.

166 per-program stock-checker loads, 119 accepted, 47 refused, 159 pending, 0 generation errors. The baseline is `kprog/results/verify-baseline-arm64-20261202` (148/325 accepted).

| Application | Baseline accepted / with P | Census accepted / loaded | Pending |
|---|---:|---:|---:|
| bcc | 22/23 | 23/23 | 0 |
| cilium | 10/27 | 11/16 | 11 |
| katran | 1/1 | 1/1 | 0 |
| otel | 4/6 | 4/5 | 1 |
| tetragon | 49/114 | 34/71 | 43 |
| tracee | 62/154 | 46/50 | 104 |
| total | 148/325 | 119/166 | 159 |

Turned programs: 5 refused-to-accepted; 2 accepted-to-refused. `transitions.tsv` lists both transition directions. Only accepted-to-refused transitions require generator-commit attribution; refused-to-accepted programs are listed without bisect or confirmation loads.

`verdicts.tsv` records every request with P. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each completed request has its retained per-program stock-checker result. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.

Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.

Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.

The parent of `ae7e9d474b` accepts both Cilium regression requests; `ae7e9d474b` refuses both. `regression-bisect.tsv` names their fresh B digests and one-load verdicts. `regression-records.tar.gz` preserves the historical-generation records, request aliases, exact inner-map shapes, guest logs and source reconstruction. The earlier `c14f4a5747` point refuses the ingress request. These five historical loads concern accepted-to-refused programs only.

Each accepted-to-refused program is a separate follow-up problem:
- `arm64_qemu_corpus_19700101_000003_297251-post-Z1F4cY` / `tail_ipv4_ct_ingress`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-jWjzAG` / `cil_lxc_policy`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'

Content-manifest reference: `f9f2e5db301a8055d11d93c2fb0db6b9799ae3fa`. Matching generated artifacts: 16; artifacts generated from earlier source content: 152; not generated: 157.

Task completion boundary: the retained translations have per-program source commits. The instruction to keep the existing generated B leaves the earlier-source translations in this census. Completing the requested single-master-commit scope requires resolving that instruction before refreshing those translations. The pending requests continue in the existing generation/load processes.
