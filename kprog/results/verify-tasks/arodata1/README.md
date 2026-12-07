# arodata1

Materialize small immutable arm64 `.rodata` `u32` lookup tables (`<= 64` entries, `<= 8` distinct nonzero values) reached by forward must-equal CFG dataflow from `ADRP`/`ADD` to `ldr wD, [xBase, xIdx, lsl #2]` in `Arm64RangeProvenance` (`kprog/verifier_shaping.py`, wired from `kprog/arm64/micro-prog/generate_micro_sim_proofs.py`).

## Verification (`/workspaces/kprog-raw/arodata1d/verdicts-20261207T175010Z`, spark2 ARM64 KVM)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-zxouP5` | `sys_exit_submit` | target | **accepted** | `384` | `16,016,899` |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | tracee control | control | `retained-index` (byte-identical) | `200` | — |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | cilium control | control | `retained-index` (byte-identical) | `272` | — |

## Coordinator note (2026-12-07T18:5xZ, review 1755Z Part A)

The control rows marked `retained-index (byte-identical)` were generated again for this batch (their `gen.json` records `"status": "generated"`, `"reused": false`); the comparison then matched the retained accepted B, and zero checker loads ran for them. COMMON line 23 asks for zero regeneration of requests that already have a retained acceptance, so later batches leave such controls out. The acceptance records of those controls stay as they are.
