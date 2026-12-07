# xcopytag1

Landed commit: `1e4842874c` (`Allow map-value and rodata sources in x86 bounded byte-copy helper`).

## Summary

- `kprog/formal/c/VerifierLoopShaping.h` (BPF-only): extended `X86_SIM_L_COPY_SCALAR8_INTO` to accept `X86_SIM_TAG_MAP_VALUE` and `X86_SIM_TAG_RODATA` sources alongside `X86_SIM_TAG_SCALAR` when copying into a `MAP_VALUE` destination via `x86_sim_bpf_copy_bytes`.

## Verification

Real stock-kernel KVM verdicts (`/workspaces/kprog-raw/xcopytag1/verdicts-20261207T120918Z/`, `/workspaces/kprog-raw/xcopytag1-ctrl/verdicts-20261207T121351Z/`):

| Request | App | Entry | Stack | Processed insns | Verdict |
|---|---|---|---|---:|---|
| `post-3EJcuD` | tracee | `sched_process_exec_signal` | `328+0` | `3,922,237` | accepted |
| `post-JnbpzZ` | tracee | `tracepoint__sched__sched_process_exec` | `440+0` | `610,345` | accepted |
| `post-039emL` | tracee | `trace_security_bpf` | `392+0` | `1,268,016` | accepted (retained-index, zero regression) |
| `post-x5cCW4` | tracee | `trace_ret_do_splice` | `440+0` | `836,821` | accepted (zero regression) |

Focused unit tests: `test_x86_byte_copy.py`, `test_x86_fixed_stack.py`, `test_x86_word_copy.py` (19/19 passed).
