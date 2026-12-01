# x86 B stack frame, offline measurements (2026-12-01)

Source of each row: the recorded B source `trusted_x86.bpf.c` of the request
(corpus/results/x86_kvm_corpus_20261201_074552_118429/details/shim-logs/kprog-verdicts/post-*/generated/),
recompiled with the packaged clang, packet-bounds, `whole_word_spills.py` and llc-18 steps of
`trusted_specializer.compile_simulator`. Frame = largest `r10 - N` in llvm-objdump of the object.
P frames and the P objects are untouched (only `x86_sim_local_bpf.h` and `x86_sim_inline.h`
changed, and only in the form used when the generator emits `X86_SIM_STACK_VALUE_WORDS`;
the array form used by the formal host oracles is unchanged).

## What changed (commit 5fe600ebc0)
A ghost stack cell was two compiler-managed values (pointer, tag byte); every join kept copies
of both in spill slots, 50 to 60 frame bytes per cell. Now a cell is one `void *volatile` frame
slot (a spill/fill of a typed pointer keeps the verifier type) and its tag is a four-bit field of
a shared `volatile __u64` tag word (tags are below 16). A tag word is rewritten whole, so a tag
known on a path stays a known constant for the verifier. Facts kept: save at a 64-bit store of a
tagged value, read at a 64-bit load, erase on any overlapping write, clear, call-frame release.

## Frames (bytes)
| request | symbol | P stack | cells | B before | B after |
|---|---|---:|---:|---:|---:|
| post-0hsayp (13 requests of this shape) | generic_kprobe_process_event | 488 | 30 | 1768 | 656 |
| post-12HsFC (16 requests of this shape) | generic_kprobe_filter_arg | 248 | 13 | 1832 | 768 |
| post-3xCflR (14) | generic_kprobe_process_filter | 280 | 26 | 944 | 416 |
| post-CstT9r (2) | generic_retkprobe_event | 296 | 28 | 1088 | 432 |
| post-UJYadG (1) | generic_kprobe_actions | 216 | 18 | 632 | 264 |
| post-BXpm8z (control) | event_wake_up_new_task | 312 | 9 | 120 | 216 |
Objdump lines of B: process_event 663k before the change, 674k after; filter_arg 535k (volatile pointer, byte tag words), 469k as committed.

Under 512: process_filter, retkprobe_event, actions, wake_up_new_task. Still above 512:
process_event (30 cells) and filter_arg (13 cells).

## Variants measured on the way (process_event / filter_arg)
| variant | process_event | filter_arg | note |
|---|---:|---:|---|
| before | 1768 | 1832 | |
| cell pointer plain local, tag word | 752 | 808 | |
| cell pointer volatile, tag byte per word-array slot | 688 | 784 | |
| as committed (volatile pointer, nibble tag words) | 656 | 768 | |
| plus register tags packed into one word | 776 | 800 | worse: tags that fold to constants had to be materialized |
| plus all GPR cells volatile in the frame | 608 (2.29M objdump lines) | 424 | process_event passes the 1M instruction limit |
What remains in these frames is the live simulator state (about 50 spill slots, 400 bytes) plus
the cells; for process_event the 30 pointer slots alone are 240 bytes.

## Not done
No guest replay: the stock verifier has not seen these objects. The frozen check is the only
x86 path that loads B (app run through the shim), process_event and filter_arg still exceed
512 bytes, and the image build relinks the host kernel while other guests run.
Next lever for the 30- and 13-cell programs: fewer cells. `check_definedness` adds the
destination of every 64-bit non-immediate store to a known stack offset
(`kprog/x86/micro-prog/x86_abi.py` line 236) whether or not the stored value can carry a tag;
a forward may-hold-tagged-value analysis would drop the cells that only ever hold scalars.
Host test for the cell facts: `kprog/formal/oracles/test_x86_stack_cell_tags_host.c`
(save/read, neighbouring cells in one tag word and across tag words, scalar overwrite loses the
type for full-word, byte and byte-count writes, all tag values 1..8, clear).
