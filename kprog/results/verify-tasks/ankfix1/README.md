# ankfix1

Extend the arm64 bounded byte-copy helper path (`kprog/verifier_shaping.py`, non-SKB/non-XDP, `limit <= 4095`) to also route `ARM64_SIM_TAG_STACK` sources through `ARM64_SIM_L_STACK_PTR_INTO` + `arm64_sim_bpf_copy_scalar8`.

## Verification

| Request | Entry | Role | Status | Stack | Processed insns | Verdicts |
| --- | --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-HV0meE` | `tracepoint__cgroup__cgroup_attach_task` | target | **accepted** | `240` | `24,676` | `/workspaces/kprog-raw/ankfix1-hv/verdicts-20261207T154658Z` |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | tracee control | control | `retained-index` (byte-identical) | `200` | — | `/workspaces/kprog-raw/ankfix1/verdicts-20261207T151505Z` |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | cilium control | control | `retained-index` (byte-identical) | `272` | — | `/workspaces/kprog-raw/ankfix1-ctrl` |
| `arm64_qemu_corpus_19700101_000002_713901-post-NKrkzP` | `trace_security_file_open` | target | **accepted** | `400` | `6,409,720` | `/workspaces/kprog-raw/ankfix1/verdicts-20261207T161902Z` (`spark1` KVM) |
