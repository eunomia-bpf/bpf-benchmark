# arm64 master per-program census

Raw run: `/workspaces/kprog-raw/acensus2/`. Receipt master: `aac5455ea10f546db3701668b311fe908066f8a4`.
UTC: 2026-12-03T04:24:58.789439+00:00.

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

Content-manifest reference: `aac5455ea10f546db3701668b311fe908066f8a4`. Matching generated artifacts: 0; artifacts generated from earlier source content: 224; not generated: 101.

The continuation retains every existing translation and records its source commit per program. The content-manifest comparison records the source coverage at the receipt master. Each retained translation is loaded once; accepted-to-refused historical attribution loads are recorded separately. Pending requests continue in the existing generation/load processes.

## Continuation diagnosis

This step read retained checker logs and the register/branch context at three refusing instructions. It started no generation or load process, stopped no retained process, and changed no production source. The preceding receipt was `20261203T041904Z`; counts are unchanged at 136 accepted / 216 loaded.

- `post-VZF03L`: source `694de620c9bb314224566dbc63c79e61fa249477`, verification tool `7af777daa2130dff6b77289e410a0e3e1cdbb473`, R2 invalid mem access 'scalar', B7144, processed 3210. The branch at B7132 takes the path assigning R2=8 at B7134, then B7135 jumps to B7142. B7144 uses R2 as an atomic u64 write address. The register is a scalar on this path.
- `post-72bGZy`: source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, verification tool `7af777daa2130dff6b77289e410a0e3e1cdbb473`, invalid write to stack R10 off=-600 size=8, B60790, processed 11748. B60789 assigns scalar zero to R2. B60790 writes it to the frame-pointer offset -600, and the checker refuses the stack write.
- `post-bbLKpz`: source `0a27d3ffa0a3b14ebfa68f928cb42919c73c5e07`, verification tool `7af777daa2130dff6b77289e410a0e3e1cdbb473`, invalid write to stack R10 off=-584 size=8, B66095, processed 12720. B66094 assigns scalar zero to R1. B66095 writes it to the frame-pointer offset -584, and the checker refuses the stack write.

The three programs remain separate follow-up problems. `regression-diagnoses.json` records source identities and exact measured outcomes. The three context files preserve 28 preceding lines and the refusing instruction. `regression-diagnoses-artifacts.tar.gz` preserves matching B/proof objects, native inputs, metadata, checker logs and batch identities. Historical transition attribution and fresh-master acceptance remain pending for these requests.

At 04:24:02Z retained generation used 9565292 KiB, with two clang processes and their two generation parents. No additional generation was started. The existing scheduler had no ready unassigned B at that point. Continue the existing workers; the retained six branch-range generation failures require the abranch change before fresh generation.
