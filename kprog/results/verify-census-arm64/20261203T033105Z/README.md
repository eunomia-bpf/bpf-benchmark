# arm64 master per-program census

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `34732ff8e8607bc77fe9f262a40c575eaab83032`.
UTC: 2026-12-03T03:31:38.629480+00:00.

208 per-program stock-checker loads, 136 accepted, 72 refused, 117 pending, 0 generation errors. The baseline is `kprog/results/verify-baseline-arm64-20261202` (148/325 accepted).

| Application | Baseline accepted / with P | Census accepted / loaded | Pending |
|---|---:|---:|---:|
| bcc | 22/23 | 23/23 | 0 |
| cilium | 10/27 | 17/26 | 1 |
| katran | 1/1 | 1/1 | 0 |
| otel | 4/6 | 4/5 | 1 |
| tetragon | 49/114 | 45/96 | 18 |
| tracee | 62/154 | 46/57 | 97 |
| total | 148/325 | 136/208 | 117 |

Turned programs: 11 refused-to-accepted; 6 accepted-to-refused. `transitions.tsv` lists both transition directions. Only accepted-to-refused transitions require generator-commit attribution; refused-to-accepted programs are listed without bisect or confirmation loads.

`verdicts.tsv` records every request with P, its first refusal diagnostic, B instruction index, processed instruction count, generation source, verification-tool commit and Spark host. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each completed request has its retained per-program stock-checker result. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.

Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.

Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.

Generator-commit attribution remains open for accepted-to-refused programs: `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy`, `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz`, `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u`, `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L`.

The parent of `ae7e9d474b` accepts both Cilium regression requests; `ae7e9d474b` refuses both. `regression-bisect.tsv` names their fresh B digests and one-load verdicts. `regression-records.tar.gz` preserves the historical-generation records, request aliases, exact inner-map shapes, guest logs and source reconstruction. The earlier `c14f4a5747` point refuses the ingress request. These five historical loads concern accepted-to-refused programs only.

Each accepted-to-refused program is a separate follow-up problem:
- `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy` / `lsm_file_open_test`; generator commit ``: arg#0 reference type('UNKNOWN ') size cannot be determined: -22
- `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz` / `trace_security_socket_sendmsg`; generator commit ``: arg#0 reference type('UNKNOWN ') size cannot be determined: -22
- `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u` / `uprobe_lkm_seeker_submitter`; generator commit ``: arg#0 reference type('UNKNOWN ') size cannot be determined: -22
- `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L` / `tail_ipv4_ct_egress`; generator commit ``: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-Z1F4cY` / `tail_ipv4_ct_ingress`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-jWjzAG` / `cil_lxc_policy`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'

Content-manifest reference: `34732ff8e8607bc77fe9f262a40c575eaab83032`. Matching generated artifacts: 3; artifacts generated from earlier source content: 211; not generated: 111.

The continuation retains every existing translation and records its source commit per program. The content-manifest comparison records the source coverage at the receipt master. Each retained translation is loaded once; accepted-to-refused historical attribution loads are recorded separately. Pending requests continue in the existing generation/load processes.

Additional fresh translations are recorded separately from the retained census. `additional-loads.tsv` gives each load phase, B digest, source commit and verdict. `additional-identities.json` and `additional-records.tar.gz` preserve their identities and records.

- `regcheck-e1bc`: 2 refused; source `736ee01b6bb40ca769b8a73c457742b70d95fbdf`.

The missing pinned libbpf dependency was initialized at caa25e0b72746fef7ea01497ece7db57187f132c. generation-recovery.tsv records 34 generation records with the missing-header diagnostic, their source commits and preserved logs. dependency-recovery.json records the restored commit and header digests. Later B generations and stock-checker verdicts have their own records.

Historical generation is pending for 4 accepted-to-refused requests. Reconstruction commits, input identities, compiler setup records and source patches are retained in new-regression-records.tar.gz.

This receipt is a continuation checkpoint. Remaining generation/load work and generator attribution stay open. Production changes: 0.
