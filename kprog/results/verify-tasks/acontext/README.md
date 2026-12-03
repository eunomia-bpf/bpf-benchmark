# arm64 Cilium context stores

Generation source: `da15e797e861f086984514c587125f904ca66017` plus `candidate.patch` (SHA-256 `478c4946243d9a2c6a8fd2b7142c138d886d493bb13fdaf962295886c4f2a3c2`). `identities.json` names the verification source, loader, compiler and kernel inputs.

Native mark/u32 at byte 168 maps to the public mark/u32 field at byte 8. Native tc_index/u16 at byte 134 maps to the public tc_index/u32 field at byte 44 after the native u16 truncation. Other addresses and widths retain their existing lowering. `layout.json` records the target kernel BTF offsets and sizes.

Design: kprog/docs/design.md states that per-instruction handler memory accesses use ordinary BPF pointer types and the existing verifier rules.

New B was generated for all 27 Cilium requests and loaded once per request in the arm64 KVM guest. Candidate Cilium accepted: 10/27 before, 17/27 after. Named context-store requests accepted: 0/12 before, 7/12 after. The 10 earlier accepted requests remain accepted.

| Request | Program | Before | After | Final refusal |
|---|---|---|---|---|
| post-1gxeTl | tail_nodeport_rev_dnat_ipv4 | refused | accepted |  |
| post-FfwBF0 | tail_nodeport_nat_ingress_ipv4 | refused | accepted |  |
| post-Jl8bn3 | cil_from_host | refused | refused | offset is outside of the packet |
| post-JtM20y | cil_from_netdev | refused | refused | offset is outside of the packet |
| post-L40QZp | tail_handle_snat_fwd_ipv4 | refused | refused | pointer += pointer prohibited |
| post-PifVKb | cil_to_container | refused | accepted |  |
| post-hpfhLs | tail_handle_ipv4_from_host | refused | accepted |  |
| post-jihsHD | tail_nodeport_nat_egress_ipv4 | refused | accepted |  |
| post-nEBXFW | tail_handle_ipv4_from_netdev | refused | refused | pointer += pointer prohibited |
| post-nYtus7 | cil_to_netdev | refused | refused | offset is outside of the packet |
| post-rG9eTP | cil_to_host | refused | accepted |  |
| post-trFLgJ | cil_to_host | refused | accepted |  |

`verdicts.tsv` covers all 27 requests. `refusal-instructions.md` records the final instruction of each refused request, and `context-store-instructions.md` lists B stores at the public field offsets. Full logs and guest kernel identities are in `verifier-logs.tar.gz`.

Raw run: `/workspaces/kprog-raw/acontext/`. The first tail_handle_ipv4_cont generation stopped at its process memory limit; its original error is retained in `build-errors/`. The subsequent generation is recorded by `retry-generation.log`.

Production landing is blocked by the required commit wrapper: `/workspaces/.agent-state/kprog-lanes/coordinator/csub/commit.sh` fixes its working directory to `/workspaces/repository` and its reference to `refs/heads/master`, while this task must commit only in its detached worktree. The checked production patch has 16 additions and one removal. The pre-commit hook passed.

The task worktree was removed after preserving its diff at `/workspaces/kprog-raw/worktrees-saved/kprog-acontext-20261203T004936Z/uncommitted.patch`. The same production diff is retained as `candidate.patch`. This receipt records the checked candidate; the production change is awaiting landing.
