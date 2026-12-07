# xmovcmp1

Preserve the 32-bit scalar SSA id link in `x86_affine_ranges` (`kprog/verifier_shaping.py`) across `movl %src32, %dst32; cmpl $imm, %src32; j{b,be,a,ae}` by branching directly on `(__u32)X86_SIM_L_READ_REG(dst)` while executing `cmpl` verbatim for flags.

## Verification (`/workspaces/kprog-raw/xmovcmp1/verdicts-20261207T162942Z`, x86-64 KVM)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `x86_kvm_corpus_20261201_143829_608812-post-0Zd0KG` | `trace_ret_kernel_write_tail` | target | **accepted** | `472+0` | `15,249,826` |
| `x86_kvm_corpus_20261201_143829_608812-post-AkiUJ2` | `trace_ret_vfs_write_tail` | target | **accepted** | `472+0` | `15,249,826` |
| `x86_kvm_corpus_20261201_172035_497709-post-mUHv5U` | cilium control | control | `retained-index` (byte-identical) | `144+0` | — |
