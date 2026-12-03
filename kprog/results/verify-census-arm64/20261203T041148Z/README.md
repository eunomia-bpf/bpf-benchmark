# arm64 master per-program census

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `434e98cfab2b5089ff47ed815658292efe64cea5`.
UTC: 2026-12-03T04:11:54.606506+00:00.

215 per-program stock-checker loads, 136 accepted, 79 refused, 105 pending, 5 generation errors. The baseline is `kprog/results/verify-baseline-arm64-20261202` (148/325 accepted).

| Application | Baseline accepted / with P | Census accepted / loaded | Pending |
|---|---:|---:|---:|
| bcc | 22/23 | 23/23 | 0 |
| cilium | 10/27 | 17/27 | 0 |
| katran | 1/1 | 1/1 | 0 |
| otel | 4/6 | 4/5 | 1 |
| tetragon | 49/114 | 45/102 | 7 |
| tracee | 62/154 | 46/57 | 97 |
| total | 148/325 | 136/215 | 105 |

Turned programs: 11 refused-to-accepted; 9 accepted-to-refused. `transitions.tsv` lists both transition directions. Only accepted-to-refused transitions require generator-commit attribution; refused-to-accepted programs are listed without bisect or confirmation loads.

`verdicts.tsv` records every request with P, its final checker refusal diagnostic, B instruction index, processed instruction count, generation source, verification-tool commit and Spark host. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each completed request has its retained per-program stock-checker result. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.

Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.

Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.

Generator-commit attribution remains open for accepted-to-refused programs: `arm64_qemu_corpus_19700101_000003_665543-post-Zt2wdi`, `arm64_qemu_corpus_19700101_000003_665543-post-j2sAMn`, `arm64_qemu_corpus_19700101_000003_665543-post-pZNANR`, `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy`, `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz`, `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u`, `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L`.

The parent of `ae7e9d474b` accepts both Cilium regression requests; `ae7e9d474b` refuses both. `regression-bisect.tsv` names their fresh B digests and one-load verdicts. `regression-records.tar.gz` preserves the historical-generation records, request aliases, exact inner-map shapes, guest logs and source reconstruction. The earlier `c14f4a5747` point refuses the ingress request. These five historical loads concern accepted-to-refused programs only.

Each accepted-to-refused program is a separate follow-up problem:
- `arm64_qemu_corpus_19700101_000003_665543-post-Zt2wdi` / `event_exit_disassociate_ctty`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000003_665543-post-j2sAMn` / `tg_kp_bprm_committing_creds`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000003_665543-post-pZNANR` / `execve_rate`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy` / `lsm_file_open_test`; generator commit ``: invalid write to stack R10 off=-600 size=8
- `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz` / `trace_security_socket_sendmsg`; generator commit ``: invalid write to stack R10 off=-584 size=8
- `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u` / `uprobe_lkm_seeker_submitter`; generator commit ``: R2 max value is outside of the allowed memory range
- `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L` / `tail_ipv4_ct_egress`; generator commit ``: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-Z1F4cY` / `tail_ipv4_ct_ingress`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-jWjzAG` / `cil_lxc_policy`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'

Content-manifest reference: `434e98cfab2b5089ff47ed815658292efe64cea5`. Matching generated artifacts: 9; artifacts generated from earlier source content: 212; not generated: 104.

The continuation retains every existing translation and records its source commit per program. The content-manifest comparison records the source coverage at the receipt master. Each retained translation is loaded once; accepted-to-refused historical attribution loads are recorded separately. Pending requests continue in the existing generation/load processes.

Additional fresh translations are recorded separately from the retained census. `additional-loads.tsv` gives each load phase, B digest, source commit and verdict. `additional-identities.json` and `additional-records.tar.gz` preserve their identities and records.

- `regcheck-e1bc`: 2 refused; source `736ee01b6bb40ca769b8a73c457742b70d95fbdf`.

The missing pinned libbpf dependency was initialized at caa25e0b72746fef7ea01497ece7db57187f132c. generation-recovery.tsv records 34 generation records with the missing-header diagnostic, their source commits and preserved logs. dependency-recovery.json records the restored commit and header digests. Later B generations and stock-checker verdicts have their own records.

Historical generation is pending for 6 accepted-to-refused requests. Reconstruction commits, input identities, compiler setup records and source patches are retained in new-regression-records.tar.gz.

This continuation collected batch053 for post-pZNANR (Tetragon execve_rate). Its baseline verdict is accepted; the new B is refused with "number of funcs in func_info doesn't match number of subprogs", B index absent, 0 processed instructions. Generation source start/end is e9525c29a56a53fb0bdc2f2440e37934c068417e; verification-tool commit is 7af777daa2130dff6b77289e410a0e3e1cdbb473. This request is a new accepted-to-refused follow-up problem, separate from the retained post-Zt2wdi and post-j2sAMn cases.

metadata-loss-diagnosis.json records the captured B digest, 1307 entry instructions and a 42-instruction arm64_sim_bpf_copy_scalar8 in .text. There are two function-info records, zero local calls, zero function-address instructions and zero allocated-section references to the extra function. The digest matches the packaged input. metadata-loss-artifacts.tar.gz preserves the generated objects and checker log; inspect-metadata.py reproduces this inspection. The same layout mechanism is described in the preceding 20261203T040545Z receipt and the aotelreg3 receipt. Exact historical transition attribution for post-pZNANR remains open. The refusal occurs before instruction processing, so there is no refusing register/branch state to inspect.

current-generation-failures.json records all five generation failures: post-fSeJSO, post-j41zMw, post-jOBI7f, post-jiR089 and post-kVC4l0. Each reports LLVM Branch target out of insn range and has no checker verdict. Their original generation records and logs are kept in current-generation-failures.tar.gz. Existing generation, scheduling and Spark loading processes continue; this step started no new generation or load and changed no production source.

Next: collect new completed batches with index-inputs.py --collect followed by acensus4-index.py before running the report. The batch result index is populated by the former; running only acensus4-index.py omits freshly collected batches until that indexing has run. Continue retained jobs.json, schedule-v2.py and generation workers. Start from /workspaces/kprog-raw/acensus2/acensus4-status.json, acensus5-report.py and this receipt's audit.json. Complete the 105 pending requests and give the five branch-range generation failures their own follow-up work. Complete historical attribution and the requested fresh-master checks only for accepted-to-refused requests; preserve every retained census verdict separately. post-pZNANR adds one problem to the earlier unresolved attribution list. The aotelreg metadata fix is the first source to inspect for the three Tetragon metadata-count cases.
