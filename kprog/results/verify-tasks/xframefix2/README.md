# xframefix2

Landed commit: `6f5979a76e` (`Preserve x86 pointer offsets, native SP dispatch, and rodata copy tags`).

## Summary

- `kprog/scalar_payload_layout.py`: fixed `low_byte_discriminator_loads` to match MIR lines with ` :: (...)` memory operands without `debug-location`, protected pre-masked tag discriminators, and added `pointer_offset_loads` to keep spill reloads feeding pointer additions (`ADD_rr` and inline `$0 += $1`) and native-SP dispatch branches (`J(EQ|NE)_ri` on negative 8-byte aligned offsets) on the BPF stack.
- `kprog/verifier_shaping.py`: extended `split_zero_extended_private_stores` to preserve full-width 64-bit spills for `ADD_rr`, inline `$0 += $1`, and `J*_rr*` comparison operands as well as any reaching store of a non-narrowed 64-bit `LDD` (via `O(blocks)` backward bitmask propagation), and aligned `append_x86_fixed_stack_load` with `X86_SIM_TAG_RODATA`.
- `kprog/x86/x86_sim_local_bpf.h`, `kprog/verifier_range_shaping.h`, and `kprog/x86/micro-prog/generate_micro_sim_proofs.py`: tagged relocated `X86_LEA_AUX_RODATA` pointers with `X86_SIM_TAG_RODATA` (`13U`) so `.rodata` loads retain kernel-memory probe-read semantics while `.rodata` `memcpy` no longer triggers an architectural fault.

## Verification

Real stock-kernel KVM verdicts (`/workspaces/kprog-raw/xframefix2d/verdicts-20261207T111736Z/`):

| Request | App | Entry | Stack | Processed insns | Verdict |
|---|---|---|---|---:|---|
| `post-039emL` | tracee | `trace_security_bpf` | `392+0` | `1,268,016` | accepted |
| `post-x5cCW4` | tracee | `trace_ret_do_splice` | `440+0` | `826,175` | accepted (zero regression) |
| `post-M2bWTw` | tetragon | `generic_retkprobe_actions` | `320+0` | `2,389,312` | accepted (zero regression) |
| `post-f1QzvV` | tracee | `trace_vfs_utimes` | `272+0` | `2,031,648` | accepted (zero regression) |

Focused unit tests: `test_x86_byte_copy.py` (2/2), `test_x86_fixed_stack.py` (12/12), `test_x86_word_copy.py` (5/5) all passed.
