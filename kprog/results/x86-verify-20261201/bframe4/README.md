# x86 B frame, erase chain by cell range (2026-12-01)

Cause: each erase site compared `index - 8*I` and `8*I - index` with the width for every ghost
cell I. The compiler shared these per-cell differences between sites that use the same index,
so each stayed live in its own frame slot (about 27 slots, 240 bytes, in process_event).

Change (kprog/x86/x86_sim_local_bpf.h, X86_SIM_L_SV_RANGE and X86_SIM_L_SV_ERASE_ONE): a site
computes two scalars, `first = index >> 3` (signed) and `end = index + width` (width above 2^40
clamped to the signed limit). Cell I is cleared when `I == first` or `I > first && 8*I < end`.
The predicate equals the previous one for every index in -100..699, 2^64-5 and 2^40, widths
0..39, 4096, 2^33, 2^41 and cells 0..59 (python check, 0 differences). The clear itself, the tag
words and the pointer slots are unchanged; no check or refusal was added.
Tried first: an empty asm barrier on the per-cell differences, frames grew (840 / 736).

Host test kprog/formal/oracles/test_x86_stack_cell_tags_host.c: "x86 stack cell tags ok".

| symbol (request) | frame before | frame now |
|---|---:|---:|
| generic_kprobe_process_event (post-0hsayp) | 624 | 416 |
| generic_kprobe_filter_arg (post-12HsFC) | 616 | 360 |
| generic_kprobe_process_filter (post-3xCflR) | 272 | 272 |
| generic_retkprobe_event (post-CstT9r) | 400 | 400 |
| generic_kprobe_actions (post-3qtMFh) | 232 | 232 |
| generic_retkprobe_actions (post-IJZVsP) | 208 | 208 |
| execve_send (post-UJYadG) | 216 | 216 |
| event_wake_up_new_task (post-BXpm8z) | 176 | 176 |
| generic_kprobe_event (post-0fR4Ud) | 80 | 80 |

Frame = largest `r10 - N` of llvm-objdump-18 (hex offsets) of the object compiled with the
`trusted_specializer.compile_simulator` steps (bcells/measure_b.py; its decimal frame column
prints 0 because objdump shows hex). No guest was run; the stock verifier has not seen these
objects.
