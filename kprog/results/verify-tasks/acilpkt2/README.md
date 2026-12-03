# arm64 Cilium preloaded packet-guard candidate

The session generated one final candidate per named request and loaded each once in a KVM guest on spark-9773. The candidate source is parent `f86f7acc24fc6815504d8294ae95c88fd5c3fed1` plus `candidate.patch`. The per-program verification tool revision is `7af777daa2130dff6b77289e410a0e3e1cdbb473`. The guest kernel identifies as `7.0.0-rc2+`; its native-link digest matches the generation digest recorded in the evidence.

| Application or request | Retained baseline | Final candidate |
|---|---|---|
| Cilium, retained full-application census | 25/27 accepted | Full-application census remains the retained 25/27; this session loads the two named requests |
| Cilium, named requests | 0/2 accepted | 1/2 accepted |
| post-JtM20y | refused, B1119, packet offset; processed 1941 | accepted; processed 6740, stack 248 |
| post-p6yvsV | refused, B232, packet offset; processed 212 | refused, B159, map-value range; processed 144, stack 88 |

The candidate carries a packet pointer loaded before the native headlen comparison, including a register-valued bound and the immediate HI/NE branch pair. Focused checks preserve pointer identity across clobbers, alternate incoming edges and comparison-register writes.

The new refusal exposes a rendering defect. Generic compare/branch fusion emits P 0x2c/0x30 as `ARM64_SIM_A64_CMP_BRANCH`, skipping the recognized guard that initializes `__a64_guard_data_34`. P 0x34 then assigns x20 from that local. B159 maps to generated C line 114, P `0x68: ldur w22, [x20, #26]`; its register state has an 8-byte map value and a four-byte read at offset 26. The next step keeps recognized guard branches out of compare/branch fusion, preserving CMP flags and emitting each guard at its native label, then generates and loads the two requests.

The candidate was saved and the worktree dropped. This session lands zero production changes. The saved worktree patch is `/workspaces/kprog-raw/worktrees-saved/kprog-acilpkt2-20261203T051052Z/uncommitted.patch`; raw outputs and `result.md` are under `/workspaces/kprog-raw/acilpkt/acilpkt2/`. `evidence.tar.gz` retains the load logs, generation records, source digests and diagnostic scripts. The initial generation stopped during editing and its partial output received no loads; both actual loads used `gen-final/`.
