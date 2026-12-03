# arm64 master per-program census

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `7614769ad547c29848577f8995d905fc9a9ab7eb`.
UTC: 2026-12-03T04:19:10.389933+00:00.

216 per-program stock-checker loads, 136 accepted, 80 refused, 103 pending, 6 generation errors. The baseline is `kprog/results/verify-baseline-arm64-20261202` (148/325 accepted).

| Application | Baseline accepted / with P | Census accepted / loaded | Pending |
|---|---:|---:|---:|
| bcc | 22/23 | 23/23 | 0 |
| cilium | 10/27 | 17/27 | 0 |
| katran | 1/1 | 1/1 | 0 |
| otel | 4/6 | 4/5 | 1 |
| tetragon | 49/114 | 45/103 | 5 |
| tracee | 62/154 | 46/57 | 97 |
| total | 148/325 | 136/216 | 103 |

Turned programs: 11 refused-to-accepted; 10 accepted-to-refused. `transitions.tsv` lists both transition directions. Only accepted-to-refused transitions require generator-commit attribution; refused-to-accepted programs are listed without bisect or confirmation loads.

`verdicts.tsv` records every request with P, its final checker refusal diagnostic, B instruction index, processed instruction count, generation source, verification-tool commit and Spark host. `identities.json` records generation commits, input and B digests, the verification-tool identities used by each batch, and Spark/kernel identities. `records.tar.gz` keeps the generation records, per-program verdict JSON, compressed verifier logs and guest logs. Each completed request has its retained per-program stock-checker result. Fresh translations with identical native bytes, entry, normalized generation context and source identities share the existing post-cache key; artifact reuse is recorded per request.

Generation used the shared master tree and its `kprog/verify/gen.py`. Source commit start/end identities are retained per program. Spark KVM guests used separate task directories and read-only kernel/root mounts. Both architecture timing baselines remained frozen.

Remaining programs and infrastructure/generation outcomes are listed in `verdicts.tsv`.

Generator-commit attribution remains open for accepted-to-refused programs: `arm64_qemu_corpus_19700101_000003_665543-post-Zt2wdi`, `arm64_qemu_corpus_19700101_000003_665543-post-j2sAMn`, `arm64_qemu_corpus_19700101_000003_665543-post-pZNANR`, `arm64_qemu_corpus_19700101_000003_665543-post-tLHZKn`, `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy`, `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz`, `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u`, `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L`.

The parent of `ae7e9d474b` accepts both Cilium regression requests; `ae7e9d474b` refuses both. `regression-bisect.tsv` names their fresh B digests and one-load verdicts. `regression-records.tar.gz` preserves the historical-generation records, request aliases, exact inner-map shapes, guest logs and source reconstruction. The earlier `c14f4a5747` point refuses the ingress request. These five historical loads concern accepted-to-refused programs only.

Each accepted-to-refused program is a separate follow-up problem:
- `arm64_qemu_corpus_19700101_000003_665543-post-Zt2wdi` / `event_exit_disassociate_ctty`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000003_665543-post-j2sAMn` / `tg_kp_bprm_committing_creds`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000003_665543-post-pZNANR` / `execve_rate`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000003_665543-post-tLHZKn` / `event_exit_acct_process`; generator commit ``: number of funcs in func_info doesn't match number of subprogs
- `arm64_qemu_corpus_19700101_000002_713901-post-72bGZy` / `lsm_file_open_test`; generator commit ``: invalid write to stack R10 off=-600 size=8
- `arm64_qemu_corpus_19700101_000002_713901-post-bbLKpz` / `trace_security_socket_sendmsg`; generator commit ``: invalid write to stack R10 off=-584 size=8
- `arm64_qemu_corpus_19700101_000002_713901-post-lqCV6u` / `uprobe_lkm_seeker_submitter`; generator commit ``: R2 max value is outside of the allowed memory range
- `arm64_qemu_corpus_19700101_000003_297251-post-VZF03L` / `tail_ipv4_ct_egress`; generator commit ``: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-Z1F4cY` / `tail_ipv4_ct_ingress`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'
- `arm64_qemu_corpus_19700101_000003_297251-post-jWjzAG` / `cil_lxc_policy`; generator commit `ae7e9d474b32355d1bdd8cfd11eb5226f15bdefd`: R2 invalid mem access 'scalar'

Content-manifest reference: `7614769ad547c29848577f8995d905fc9a9ab7eb`. Matching generated artifacts: 0; artifacts generated from earlier source content: 223; not generated: 102.

The continuation retains every existing translation and records its source commit per program. The content-manifest comparison records the source coverage at the receipt master. Each retained translation is loaded once; accepted-to-refused historical attribution loads are recorded separately. Pending requests continue in the existing generation/load processes.


Continuation diagnosis: post-tLHZKn / event_exit_acct_process is the newly collected Tetragon accepted-to-refused request. Its retained generation source is e7e8cebd13c4c917829af641be7e147a7c5556b7; the load used kprog/verify commit 7af777daa2130dff6b77289e410a0e3e1cdbb473. The checker reports "number of funcs in func_info doesn't match number of subprogs", before B instruction processing (0 processed instructions, no B index). The object has a 42-instruction .text function arm64_sim_bpf_copy_scalar8, an extra function-info record, no BPF calls or function-address instructions, and no allocated relocations to that extra function. metadata-loss-diagnosis.json, metadata-loss-artifacts.tar.gz and new-loss-verifier-summary.tsv preserve this evidence. This request is a separate follow-up problem.

Commit e2acbd78ac changes the arm64 byte-copy subprogram to static linkage. A newly generated B at current master has not been loaded for this request in this session; historical transition attribution and current-master status remain open.

There are 6 retained LLVM generation failures, listed with source start/end commits in current-generation-failures.json; they have no checker verdict. Newly recorded post-pzCbRM reports "Branch target out of insn range".

Next step: collect retained worker outputs with index-inputs.py --collect, rebuild acensus4-index.py, inspect acensus4-status.py, and continue the pending census. Generate and load fresh current-master B once for each accepted-to-refused request, including post-tLHZKn, after the existing generation workload allows it. Use the existing accepted-to-refused historical attribution records and acensus4-bisect-generate.py; complete only the loss attributions. Inspect the landed long-branch fix before generating the six previously failed requests again.
