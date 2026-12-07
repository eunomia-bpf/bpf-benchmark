# amapidx1-sweep

Verification of five remaining arm64 Tracee singletons on landed `master` (`23edffc858`, `amapidx1`) in a real stock AArch64 KVM guest (`spark2`, kernel 6.19.6).

## Results (`/workspaces/kprog-raw/amapidx1-sweep/verdicts-20261207T153842Z`)

| Request | Entry | Status | Stack | Processed insns | Notes |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-1VzzDW` | `trace_sys_exit` | **accepted** | `224` | `19,341` | Newly accepted |
| `arm64_qemu_corpus_19700101_000002_713901-post-X3m69G` | `trace_vfs_utimes` | **accepted** | `384` | `7,994,239` | Newly accepted |
| `arm64_qemu_corpus_19700101_000002_713901-post-HV0meE` | `tracepoint__cgroup__cgroup_attach_task` | refused | `248` | `9,420` | `B5705` R2 min value OOB |
| `arm64_qemu_corpus_19700101_000002_713901-post-zxouP5` | `sys_exit_submit` | refused | `376` | `24,008` | `B13779` R1 max value OOB |
| `arm64_qemu_corpus_19700101_000002_713901-post-t69qvy` | `trace_security_bprm_creds_for_exec` | refused | `312` | `16,777,217` | `B7271` complexity limit |

Net: +2 newly accepted arm64 Tracee programs (`post-1VzzDW`, `post-X3m69G`).
