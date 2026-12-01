# x86 B stack cells: may-hold-tagged-value analysis (2026-12-01)

`check_definedness` (kprog/x86/micro-prog/x86_abi.py) now tracks, per register, the set of
simulator tags its value may carry, and, for the whole program, the tags that stores may leave in
stack cells (per exact offset, plus stores to unknown addresses; iterated to a fixed point).
A 64-bit store gets a ghost cell only when its source may carry a tag other than scalar.
Unsure cases keep the cell: instructions without an exact tag rule leave their destination at
any-tag, xmm0 moves are any-tag, `memcpy`/`memset` and copy helpers from the stack widen the
cell tags, helper returns are scalar or map-value, pushed return addresses keep their CODE cell.
For raw (non-XDP/skb) contexts a load from the context gives no packet pointer.
`measure_b.py` regenerates B from a recorded request (proof object, metadata) with the current
generator and, with argument 1, compiles it with the `trusted_specializer.compile_simulator`
steps; `frame.sh` reads the largest `r10 - N` of the objects. Host test:
kprog/formal/oracles/test_x86_stack_cell_tags_host.c (new case: dropped words neither save a
fact nor disturb listed neighbours).

## Cells, all 115 requests of corpus x86_kvm_corpus_20261201_074552_118429 (cells.tsv)
process_event 30 -> 28; filter_arg 13 -> 6; process_filter 26 -> 11; retkprobe_event 28 -> 25;
actions 12 -> 9; retkprobe_actions 11 -> 7; execve_send 18 -> 9; event_wake_up_new_task 9 -> 4;
kprobe_event 3 -> 2; setup_event 4 -> 1. Two request directories have no artifacts.json.

## Frames in bytes (frames-after.tsv; one request per shape)
| symbol | cells | frame at 5fe600ebc0 | frame now |
|---|---:|---:|---:|
| generic_kprobe_process_event (post-0hsayp) | 30 -> 28 | 656 | 624 |
| generic_kprobe_filter_arg (post-12HsFC) | 13 -> 6 | 768 | 616 |
| generic_kprobe_process_filter (post-3xCflR) | 26 -> 11 | 416 | 272 |
| generic_retkprobe_event (post-CstT9r) | 28 -> 25 | 432 | 400 |
| generic_kprobe_actions (post-3qtMFh) | 12 -> 9 | | 232 |
| generic_retkprobe_actions (post-IJZVsP) | 11 -> 7 | | 208 |
| execve_send (post-UJYadG) | 18 -> 9 | | 216 |
| event_wake_up_new_task (post-BXpm8z, control) | 9 -> 4 | 216 | 176 |
| generic_kprobe_event (post-0fR4Ud) | 3 -> 2 | | 80 |

Still above 512: process_event (624) and filter_arg (616). The 13 Tetragon generic_kprobe/retkprobe
request shapes are the rows above. OTel perf_unwind_python is not among this corpus' request
directories, so it was not measured. No guest replay was run; the stock verifier has not seen
these objects.
