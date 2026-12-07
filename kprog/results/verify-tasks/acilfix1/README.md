# acilfix1

Extend `Arm64RangeProvenance.entry_skb_headlen_branch` (`kprog/verifier_shaping.py`) to preserve two native arm64 SKB headlen guard forms:
1. Non-preloaded `b.hi` with integer immediate threshold (`cmp wHeadlen, #N; b.hi target -> ldr xD, [ctx, #0xd0]`), unlocking `post-p6yvsV` (`tail_no_service_ipv4`).
2. Flipped register comparison (`cmp wThreshold, wHeadlen; b.hi fail / b.ls ok`), unlocking `post-JtM20y` (`cil_from_netdev`).

## Verification (`/workspaces/kprog-raw/acilfix1/verdicts-20261207T153930Z`)

| Request | Entry | Role | Status | Stack | Processed insns |
| --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000003_297251-post-JtM20y` | `cil_from_netdev` | target | **accepted** | `216` | `6,817` |
| `arm64_qemu_corpus_19700101_000003_297251-post-p6yvsV` | `tail_no_service_ipv4` | target | **accepted** | `144` | `6,662` |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | cilium control | control | `retained-index` (byte-identical) | `272` | — |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | tracee control | control | `retained-index` (byte-identical) | `200` | — |

With these two programs accepted, 0 verifiable arm64 Cilium programs remain refused.
