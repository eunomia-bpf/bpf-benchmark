# xmapidx1: Route variable-indexed x86 MAP_VALUE reads in tracing programs through bpf_probe_read_kernel

- Landed commit: `06b763580dfd589c0ed0de8b0a2951618101c54c`
- Change: Added BPF-only `x86_sim_bpf_probe_read_indexed` in `kprog/x86/x86_sim_local_bpf.h` so variable-indexed `X86_SIM_TAG_MAP_VALUE` loads (`X86_MEM_AUX_INDEX(AUX) != X86_REG_NONE`) in non-SKB, non-XDP programs read kernel memory through `bpf_probe_read_kernel`, keeping fixed-offset map loads direct and leaving SKB/XDP and non-BPF/formal builds unchanged.
- Raw artifacts: `/workspaces/kprog-raw/xmapidx1b/` and `/workspaces/kprog-raw/xmapidx1-harvest/`
- Stock x86-64 KVM verdicts:
  - `/workspaces/kprog-raw/xmapidx1b/verdicts-20261207T134222Z/`
  - `/workspaces/kprog-raw/xmapidx1-harvest/verdicts-20261207T134744Z/`

## Newly accepted x86-64 requests (+6)

| Request | App | Entry | Stack (B) | Processed insns | Verdict |
| --- | --- | --- | ---: | ---: | --- |
| `x86_kvm_corpus_20261201_143829_608812-post-GZE1UT` | tracee | `trace_ret_process_vm_writev` | 288+0 | 1,715,099 | accepted |
| `x86_kvm_corpus_20261201_143829_608812-post-Gx7hFK` | tracee | `trace_ret_dup2` | 288+0 | 1,715,099 | accepted |
| `x86_kvm_corpus_20261201_143829_608812-post-ei9IjK` | tracee | `trace_ret_ptrace` | 288+0 | 1,715,099 | accepted |
| `x86_kvm_corpus_20261201_143829_608812-post-fQC7PG` | tracee | `trace_ret_dup3` | 288+0 | 1,715,099 | accepted |
| `x86_kvm_corpus_20261201_143829_608812-post-i1uoaS` | tracee | `trace_ret_dup` | 288+0 | 1,715,099 | accepted |
| `x86_kvm_corpus_20261201_143829_608812-post-y674rb` | tracee | `trace_ret_arch_prctl` | 288+0 | 1,715,099 | accepted |

## Control and unit tests

- `post-x5cCW4` (`tracee`, `trace_ret_do_splice`): accepted (`stack=440+0`, `836,878` insns — zero regression).
- Unit tests (`test_x86_fixed_stack`, `test_x86_byte_copy`, `test_x86_word_copy`): 19/19 pass.

## Correction (coordinator, 2026-12-07T14:5xZ, review 20261207T1355Z Part A)
- Entry names follow /workspaces/kprog-raw/xmapidx1b/verdicts-20261207T134222Z/batch-summary.json: post-Gx7hFK is trace_ret_dup2 and post-x5cCW4 is trace_ret_do_splice.
- post-x5cCW4 had an earlier retained acceptance (vfhist23; xframefix2 line 18); this batch loaded it again. COMMON line 23: accepted requests keep their acceptance with zero regeneration and zero reload. Both records stay.
