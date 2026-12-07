# xcilsvfix1: guard x86 fixed stack reload saved-value access by stack_value_words

- Kernel / environment: stock x86-64 Linux KVM guest (`virtme-ng`)
- Raw artifacts: `/workspaces/kprog-raw/xcilsvfix1/verdicts-20261207T145907Z/`

## Root cause and fix

`X86_SIM_STACK_VALUE_WORDS` in `kprog/x86/micro-prog/generate_micro_sim_proofs.py` declares `__x86_stack_value_ptr_<cell>` only for cells in `stack_value_words`. `append_x86_fixed_stack_load` in `kprog/verifier_shaping.py` previously emitted `X86_SIM_L_SV_PTR(cell)` unconditionally for aligned allocated fixed reloads, breaking BPF C compilation (`use of undeclared identifier '__x86_stack_value_ptr_2'`) on four Cilium requests. Passing `stack_value_words` into `append_x86_fixed_stack_load` and initializing `__x86_fixed_saved = {0}` when `cell` is omitted matches `X86_SIM_L_STACK_VALUES_READ` semantics and restores clean compilation.

## Verification results (+2 Cilium x86-64)

| Request | App | Entry | Verdict | Stack | Processed insns | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
| `x86_kvm_corpus_20261201_172035_497709-post-Jv6IVi` | cilium | `tail_nodeport_nat_ingress_ipv4` | accepted | `120+0` | `23786` | direct KVM load (`vindex` key `e7b5db4a32592d095261e8f53652df35d1b751c625c42a2e5c8e1c79bbd44229`) |
| `x86_kvm_corpus_20261201_172035_497709-post-odVNUI` | cilium | `tail_nodeport_nat_ingress_ipv4` | accepted (`vindex` match) | `120+0` | `23786` | identical `B` and context digest matching `post-Jv6IVi` |
| `x86_kvm_corpus_20261201_172035_497709-post-mUHv5U` | cilium | `tail_nodeport_nat_egress_ipv4` | accepted (control) | `144+0` | `12454` | `retained-index` (byte-identical, zero regression) |
| `x86_kvm_corpus_20261201_172035_497709-post-e5xyPj` | cilium | `tail_handle_ipv4` | refused (`B2027`) | `160+0` | `821` | compiles cleanly; fails at `R0 invalid mem access 'scalar'` (null trap on unchecked zero divisor from `cilium_lb4_services`) |
| `x86_kvm_corpus_20261201_172035_497709-post-m1VTfF` | cilium | `tail_handle_ipv4` | refused (`B2027`) | `160+0` | `821` | identical to `post-e5xyPj` |
