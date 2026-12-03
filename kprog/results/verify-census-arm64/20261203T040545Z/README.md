# arm64 master per-program census

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `e9525c29a56a53fb0bdc2f2440e37934c068417e`.
UTC: 2026-12-03T04:06:50.692441+00:00.

214 per-program stock-checker loads, 136 accepted, 78 refused, 108 pending, 3 generation errors. The baseline is `kprog/results/verify-baseline-arm64-20261202` (148/325 accepted).

| Application | Baseline accepted / with P | Census accepted / loaded | Pending |
|---|---:|---:|---:|
| bcc | 22/23 | 23/23 | 0 |
| cilium | 10/27 | 17/27 | 0 |
| katran | 1/1 | 1/1 | 0 |
| otel | 4/6 | 4/5 | 1 |
| tetragon | 49/114 | 45/101 | 10 |
| tracee | 62/154 | 46/57 | 97 |
| total | 148/325 | 136/214 | 108 |

Turned programs: 11 refused-to-accepted; 8 accepted-to-refused. `transitions.tsv` lists both transition directions. Only accepted-to-refused transitions require generator-commit attribution; refused-to-accepted programs are listed without bisect or confirmation loads.

`verdicts.tsv` records every request with P, its final checker refusal diagnostic, B instruction index, processed instruction count, generation source, verification-tool commit and Spark host. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each completed request has its retained per-program stock-checker result. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.

Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.

Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.

Generator-commit attribution remains open for accepted-to-refused programs: `arm64_qemu_corpus_19700101_000003_665543-post-Zt2wdi`, `arm64_qemu_corpus_19700101_000003_665543-post-j2sAMn`, `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy`, `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz`, `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u`, `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L`.

The parent of `ae7e9d474b` accepts both Cilium regression requests; `ae7e9d474b` refuses both. `regression-bisect.tsv` names their fresh B digests and one-load verdicts. `regression-records.tar.gz` preserves the historical-generation records, request aliases, exact inner-map shapes, guest logs and source reconstruction. The earlier `c14f4a5747` point refuses the ingress request. These five historical loads concern accepted-to-refused programs only.

Each accepted-to-refused program is a separate follow-up problem:
- `arm64_qemu_corpus_19700101_000003_665543-post-Zt2wdi` / `event_exit_disassociate_ctty`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000003_665543-post-j2sAMn` / `tg_kp_bprm_committing_creds`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy` / `lsm_file_open_test`; generator commit ``: invalid write to stack R10 off=-600 size=8
- `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz` / `trace_security_socket_sendmsg`; generator commit ``: invalid write to stack R10 off=-584 size=8
- `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u` / `uprobe_lkm_seeker_submitter`; generator commit ``: R2 max value is outside of the allowed memory range
- `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L` / `tail_ipv4_ct_egress`; generator commit ``: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-Z1F4cY` / `tail_ipv4_ct_ingress`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-jWjzAG` / `cil_lxc_policy`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'

Content-manifest reference: `e9525c29a56a53fb0bdc2f2440e37934c068417e`. Matching generated artifacts: 7; artifacts generated from earlier source content: 212; not generated: 106.

The continuation retains every existing translation and records its source commit per program. The content-manifest comparison records the source coverage at the receipt master. Each retained translation is loaded once; accepted-to-refused historical attribution loads are recorded separately. Pending requests continue in the existing generation/load processes.

Additional fresh translations are recorded separately from the retained census. `additional-loads.tsv` gives each load phase, B digest, source commit and verdict. `additional-identities.json` and `additional-records.tar.gz` preserve their identities and records.

- `regcheck-e1bc`: 2 refused; source `736ee01b6bb40ca769b8a73c457742b70d95fbdf`.

The missing pinned libbpf dependency was initialized at caa25e0b72746fef7ea01497ece7db57187f132c. generation-recovery.tsv records 34 generation records with the missing-header diagnostic, their source commits and preserved logs. dependency-recovery.json records the restored commit and header digests. Later B generations and stock-checker verdicts have their own records.

Historical generation is pending for 6 accepted-to-refused requests. Reconstruction commits, input identities, compiler setup records and source patches are retained in new-regression-records.tar.gz.

This step diagnosed post-Zt2wdi and post-j2sAMn from their retained batch052 results. Each has two ELF functions and two BTF function records, but zero local calls, zero function-address instructions, and zero allocated-section references to the extra function. The extra .text function is the 42-instruction arm64_sim_bpf_copy_scalar8 introduced in 7781c68d58. Entry sections contain 649 and 1704 instructions respectively. metadata-loss-diagnosis.json and metadata-loss-artifacts.tar.gz retain the evidence.

The loader appends every other executable section in relocate_trusted_proof, kprog/libnativeloader/src/native_loader_trusted.cpp:2620-2660, then emits a function record per placement at 2863-2884. The stock checker reports "number of funcs in func_info doesn't match number of subprogs", with 0 processed instructions. This is the same loaded-layout mechanism documented for OTel in kprog/results/verify-tasks/aotelreg/README-aotelreg3.md. The source introduction is identified; the required historical parent/commit loads for exact transition attribution remain pending.

The final checker refusals for the retained Tracee regressions are: post-72bGZy, invalid write to stack at B60790, offset -600, 11748 processed; post-bbLKpz, invalid write to stack at B66095, offset -584, 12720 processed; post-lqCV6u, R2 max value outside the allowed map memory range at B39105, 1617420 processed. Earlier preliminary UNKNOWN argument messages precede these final refusals. This receipt records the final checker messages and their instruction indices.

The separate landed Cilium repair ab681a116d retains accepted fresh translations of post-Z1F4cY and post-jWjzAG, within its 25/27 Cilium receipt at kprog/results/verify-tasks/acilreg/. Its application results remain separate from this retained census. This step performed no new master load, so current-master regression status is still to be established as requested.

Next: continue the retained generation and Spark loading processes; collect the uncompleted requests from /workspaces/kprog-raw/acensus2/. Start from acensus5-report.py, acensus4-index.py, schedule-v2.py, jobs.json and acensus4-status.json. For each accepted-to-refused request, complete the pending historical attribution and one newly generated master check, keeping earlier verdicts. The six unattributed requests are post-Zt2wdi, post-j2sAMn, post-72bGZy, post-bbLKpz, post-lqCV6u and post-VZF03L. Each remains a separate follow-up problem; the first two share the source-proof layout mechanism above. Use the existing OTel layout diagnosis when coordinating their fixes.

Generation failures for post-fSeJSO, post-j41zMw and post-jOBI7f report LLVM Branch target out of insn range and have no checker verdict. Resource events and unfinished generation remain in the retained raw directory. Existing processes are preserved. This is a continuation checkpoint; production changes: 0.
