# amapidx1: arm64 discriminator webs, stack materialization, affine intervals, and indexed map reads

- Kernel / environment: stock arm64 Linux guest (`qemu-system-aarch64`) and stock x86-64 KVM (`virtme-ng`)
- Raw artifacts:
  - `/workspaces/kprog-raw/amapidx1g/verdicts-20261207T144152Z/`
  - `/workspaces/kprog-raw/amapidx1-ctrl-a64/verdicts-20261207T150612Z/`
  - `/workspaces/kprog-raw/amapidx1-ctrl-x86/`

## Verification results (+1 newly accepted arm64 Tracee; 5 twins queued for harvest)

| Request | Arch | App | Entry | Verdict | Stack | Processed insns | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `arm64_qemu_corpus_19700101_000002_713901-post-7Qnv2s` | arm64 | tracee | `trace_ret_dup` | accepted | `384` | `3639800` | cleared `B9844`, `B13035`, `B16259`, `B12625` |
| `arm64_qemu_corpus_19700101_000002_713901-post-5FEYzJ` | arm64 | tracee | `trace_ret_sock_alloc_file` | accepted (control) | `200` | `49638` | improved from `208 B` / `83983` insns |
| `arm64_qemu_corpus_19700101_000003_297251-post-L40QZp` | arm64 | cilium | `tail_handle_snat_fwd_ipv4` | accepted (control) | `272` | `272562` | improved from `288 B` / `283236` insns |
| `x86_kvm_corpus_20261201_172035_497709-post-mUHv5U` | x86-64 | cilium | `tail_nodeport_nat_egress_ipv4` | accepted (control) | `144+0` | `12454` | `retained-index` (byte-identical) |

## Coordinator note (2026-12-07T16:5xZ, review 1615Z Part A)

`post-L40QZp` was already accepted in asweep1 (`kprog/results/verify-tasks/asweep1/README.md:16`). The control batch `/workspaces/kprog-raw/amapidx1-ctrl-a64/verdicts-20261207T150612Z/` (claim exit 1 at 15:06:13Z) loaded it again, which is outside the scope of COMMON line 23 (generate and load only named requests that still lack a retained acceptance). Its row above is kept as recorded; the asweep1 acceptance remains the counted record, and the census adds nothing for this row. The other control rows (`post-5FEYzJ`, `post-mUHv5U` and the x86 controls) are index reuse.
