# acopygap1

Allow a single unrelated non-incoming `mov` gap between `mov counter, xzr` and `sub wBound, wSrc, #1` in `append_bounded_copy` (`kprog/verifier_shaping.py`) for arm64 variable-bound byte-copy loops.

## Verification (`/workspaces/kprog-raw/acopygap1/verdicts-20261207T182219Z`, spark2 ARM64 KVM)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-t69qvy` | `trace_security_bprm_creds_for_exec` | target | **accepted** | `312` | `3,507,441` |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | tracee control | control | `retained-index` (byte-identical) | `200` | — |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | cilium control | control | `retained-index` (byte-identical) | `272` | — |
