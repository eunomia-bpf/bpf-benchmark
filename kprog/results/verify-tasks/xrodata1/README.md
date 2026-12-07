# xrodata1

Materialize indexed 32-bit loads from small immutable `.rodata` `u32` tables (`<= 64` entries, `<= 8` distinct nonzero values) in `x86_affine_ranges` (`kprog/verifier_shaping.py`, wired with `rodata_blobs=rodata` in `kprog/x86/trusted_specializer.py`) using forward must-equal CFG tracking from `lea <rodata>(%rip)` and bitmask constant dispatch when `idx < count`, preserving the original `X86_OP_MOV_LOAD` verbatim otherwise.

## Verification (`/workspaces/kprog-raw/xrodata1/verdicts-20261207T194417Z`, x86-64 KVM)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `x86_kvm_corpus_20261201_143829_608812-post-8wjan3` | `sys_exit_submit` | target | **accepted** | `304+0` | `993,869` |
| `x86_kvm_corpus_20261201_172035_497709-post-mUHv5U` | cilium control | control | `retained-index` (byte-identical) | `144+0` | — |
