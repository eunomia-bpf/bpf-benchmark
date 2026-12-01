# x86 B frame, contributor breakdown and off-stack scalar state (2026-12-01)

Inputs: post-0hsayp (generic_kprobe_process_event, 28 cells) and post-12HsFC
(generic_kprobe_filter_arg, 6 cells) of corpus x86_kvm_corpus_20261201_074552_118429, regenerated
with the generator at HEAD, compiled with the `trusted_specializer.compile_simulator` steps
(bcells/measure_b.py), frame = largest `r10 - N` in llvm-objdump-18. `slot-uses.txt` lists, per
variant, every frame slot (bytes below r10) with its number of load/store instructions.

## Contributors (baseline, HEAD)
| | process_event 624 B | filter_arg 616 B |
|---|---|---|
| frame slots | 78 | 77 |
| slots with >= 1000 accesses | 37 | 5 |
| slots with <= 20 accesses | 27 | 31 |
| volatile pointer slots (cells) | 28 x 8 = 224 B (slots 48..264) | 6 x 8 = 48 B |
| tag words (nibble tags) | 2 slots, 16 B | 1 slot, 8 B |
| register spills of simulator values | remaining ~48 slots, ~380 B | remaining ~70 slots, ~560 B |

The rarely used slots at the top of both frames (process_event 384..624, 30 slots; filter_arg
about 250..616) are not simulator registers or flags. Their code is the ghost-cell erase chain:
`index - start_i` of the stack-value cells (`if (idx-start < 8 || start-idx < width)` followed by
the pointer-slot clear and the tag-word nibble mask), one value per cell, computed once and reloaded
by later erase chains over the same index (def plus about four reloads per slot).

## Scalar simulator state off the stack (not committed)
Variant v1 moved native_stack_base, the six flags, xmm0_lo/hi and ret_addr into a private struct in
the `.bss.kprog_stack` map value (the arena's section, so no loader change; the state-struct host
form untouched). Result: process_event 624 -> 624, filter_arg 616 -> 624. The frame did not shrink,
so the production change was not committed: those values are not what occupies the spill slots;
LLVM keeps them in registers or already folds them. Also tried: a compiler barrier on the erase
index per site and per cell (ERASE and ERASE_BYTES, ERASE_ONE): the erase-chain code and its spill
slots came out identical, so the cell-offset values are shared across more than that macro.

## Where the next bytes are
Both over-512 frames are dominated by the per-cell `index - start_i` values of the erase chains
(about 240 B in process_event) and by 28 pointer slots (224 B), in a frame of about 400 B of spills
that the pointer slots do not cause. Candidates not yet tried: derive the touched cells from
`index >> 3` once per site (so only the neighbouring cells are compared), or give each erase
site its own non-shared comparison form; both change B's checking structure and need a guest replay.
No guest was run.
