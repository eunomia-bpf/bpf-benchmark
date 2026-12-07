# acmpfix1-twins

Harvest remaining arm64 `generic_kprobe_actions` twins (13 programs) and `post-XNsb6b` (`trace_ret_arch_prctl`) on landed `acmpfix1` (`66a1473a66`).

## Verification (`/workspaces/kprog-raw/acmpfix1-twins/verdicts-20261207T173253Z`, spark1 ARM64 KVM)

- `arm64_qemu_corpus_19700101_000003_665543-post-Bf5yku` (`generic_kprobe_actions`): **accepted** (`stack=360`, `processed=7,193,137`).
- `arm64_qemu_corpus_19700101_000002_713901-post-XNsb6b` (`trace_ret_arch_prctl`): **accepted** (`stack=384`, `processed=3,165,263`).
- `post-3zovZd`, `post-HCnxIk`, `post-fayuJ6`, `post-xz4GBL` (`generic_kprobe_actions`): `retained-index` (identical `vindex` key to accepted `post-L0IGP2`).
- `post-DUFRyj`, `post-LuC5RJ`, `post-RVM6s0`, `post-feY8zb`, `post-naCrOO`, `post-namdQ3`, `post-nozo2A`, `post-vApDss` (`generic_kprobe_actions`): identical `vindex` key to accepted `post-Bf5yku` (`stack=360`, `processed=7,193,137`).
