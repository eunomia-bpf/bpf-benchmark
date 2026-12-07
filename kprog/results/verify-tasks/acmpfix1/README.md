# acmpfix1

Fuse arm64 32-bit signed immediate compare-and-branch (`cmp wS, #imm; b.lt/b.ge/b.le/b.gt`) directly on `(__s32)(__u32)wS` in `Arm64RangeProvenance` (`kprog/verifier_shaping.py`) while keeping `cmp` verbatim for flags, and skip capacity-enumeration `bpf_for` on incoming compares when a signed branch is fused.

## Verification (`/workspaces/kprog-raw/acmpfix1c/verdicts-20261207T171546Z`, spark2 ARM64 KVM)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000003_665543-post-L0IGP2` | `generic_kprobe_actions` | target | **accepted** | `360` | `7,193,137` |
| `arm64_qemu_corpus_19700101_000003_665543-post-vA39Fl` | `generic_retkprobe_actions` | target | **accepted** | `400` | `7,163,971` |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | tracee control | control | `retained-index` (byte-identical) | `200` | — |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | cilium control | control | `retained-index` (byte-identical) | `272` | — |

## Coordinator note (2026-12-07T18:5xZ, review 1755Z Part A)

The control rows marked `retained-index (byte-identical)` were generated again for this batch (their `gen.json` records `"status": "generated"`, `"reused": false`); the comparison then matched the retained accepted B, and zero checker loads ran for them. COMMON line 23 asks for zero regeneration of requests that already have a retained acceptance, so later batches leave such controls out. The acceptance records of those controls stay as they are.
