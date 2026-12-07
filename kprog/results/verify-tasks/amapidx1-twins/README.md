# amapidx1-twins

Verification of the five remaining arm64 Tracee `trace_ret_*` programs on landed `master` (`23edffc858`, `amapidx1`) in a real stock AArch64 KVM guest (`spark1`, kernel 6.19.6).

## Results (`/workspaces/kprog-raw/amapidx1-twins/verdicts-20261207T152706Z`)

| Request | Entry | Status | Stack | Processed insns | Notes |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-5BycZy` | `trace_ret_dup3` | **accepted** | `384` | `3,639,800` | Direct stock-kernel KVM load |
| `arm64_qemu_corpus_19700101_000002_713901-post-Fa3tiZ` | `trace_ret_process_vm_writev` | **accepted** | `384` | `3,639,800` | Direct stock-kernel KVM load |
| `arm64_qemu_corpus_19700101_000002_713901-post-NgKbN3` | `trace_ret_dup2` | **accepted** | `384` | `3,639,800` | Direct stock-kernel KVM load |
| `arm64_qemu_corpus_19700101_000002_713901-post-hy9rXv` | `trace_ret_ptrace` | **accepted** | `384` | `3,639,800` | Direct stock-kernel KVM load |
| `arm64_qemu_corpus_19700101_000002_713901-post-XNsb6b` | `trace_ret_arch_prctl` | **accepted** | `384` | `3,639,800` | Byte-identical `trusted_arm64.bpf.o` and identical `vindex` key to `post-NgKbN3` |

All 5/5 arm64 `trace_ret_*` twins are accepted (+5 newly accepted arm64 Tracee programs on `master`).
