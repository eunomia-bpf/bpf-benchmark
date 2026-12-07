# xcilsweep1: x86-64 Cilium verification sweep on landed master

- Base commit: `6847b1a36690664c74bd84804ef573f6bb8e7e5e`
- Kernel / environment: stock x86-64 Linux KVM guest (`virtme-ng`)
- Raw artifacts: `/workspaces/kprog-raw/xcilsweep1/verdicts-20261207T145236Z/`

## Newly accepted requests (+2 Cilium x86-64)

| Request | App | Entry | Verdict | Stack | Processed insns | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `x86_kvm_corpus_20261201_172035_497709-post-mUHv5U` | cilium | `tail_nodeport_nat_egress_ipv4` | accepted | `144+0` | `12454` | direct KVM load (`vindex` key `549f76f6d66a28faec5895bd1f50bf4a9499f061a989a531c46ae1c9ce6be8b3`) |
| `x86_kvm_corpus_20261201_172035_497709-post-tH0EJj` | cilium | `tail_nodeport_nat_egress_ipv4` | accepted (`vindex` match) | `144+0` | `12454` | identical `B` and context digest matching `post-mUHv5U` (`549f76f6d66a28faec5895bd1f50bf4a9499f061a989a531c46ae1c9ce6be8b3`) |

## Generation errors identified for follow-up

Four stale Cilium requests (`post-Jv6IVi`, `post-odVNUI` for `tail_nodeport_nat_ingress_ipv4`; `post-e5xyPj`, `post-m1VTfF` for `tail_handle_ipv4`) failed BPF C compilation with `use of undeclared identifier '__x86_stack_value_ptr_2'` in `append_x86_fixed_stack_load` because `X86_SIM_STACK_VALUE_WORDS` omits stack words with no saved pointer/narrow store while `append_x86_fixed_stack_load` emitted `X86_SIM_L_SV_PTR(cell)` unconditionally.
