# agotolfix1

Add `__builtin_unreachable();` immediately after both BPF-only `asm goto("gotol %l0" : : : : ...)` emissions in `kprog/verifier_shaping.py` (`Arm64RangeProvenance`) so LLVM does not retain unreachable fallthrough blocks after unconditional `gotol`.

## Verification (`/workspaces/kprog-raw/agotolfix1/verdicts-20261207T161848Z`, `spark2` ARM64 KVM)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-LZV15h` | `sched_process_exec_event_submit_tail` | target | **accepted** | `336` | `3,226,440` |
| `arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W` | `sched_process_exec_signal` | target | **accepted** | `320` | `15,811,577` |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | tracee control | control | `retained-index` (byte-identical) | `200` | — |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | cilium control | control | `retained-index` (byte-identical) | `272` | — |
