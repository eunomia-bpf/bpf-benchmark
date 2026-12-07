# xctxnull1

Preserve `PTR_TO_CTX` (`X86_SIM_TAG_ABI`) across `testq %r, %r; je/jne` in `x86_affine_ranges` (`kprog/verifier_shaping.py`) by testing a `KPROG_C_VALUE_BARRIER_VAR`-protected copy so LLVM does not constant-fold `ctx` to `0` on the zero branch before `bpf_tail_call`.

## Verification (`/workspaces/kprog-raw/xctxnull1/verdicts-20261207T172011Z`, x86-64 KVM)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `x86_kvm_corpus_20261201_143829_608812-post-LYc4yz` | `trace_ret_vfs_read_tail` | target | **accepted** | `424+0` | `2,666,902` |
| `x86_kvm_corpus_20261201_143829_608812-post-XxEgoz` | `trace_ret_vfs_readv_tail` | target | **accepted** | `432+0` | `10,332,624` |
| `x86_kvm_corpus_20261201_172035_497709-post-mUHv5U` | cilium control | control | `retained-index` (byte-identical) | `144+0` | — |

## Coordinator note (2026-12-07T18:5xZ, review 1755Z Part A)

The control rows marked `retained-index (byte-identical)` were generated again for this batch (their `gen.json` records `"status": "generated"`, `"reused": false`); the comparison then matched the retained accepted B, and zero checker loads ran for them. COMMON line 23 asks for zero regeneration of requests that already have a retained acceptance, so later batches leave such controls out. The acceptance records of those controls stay as they are.
