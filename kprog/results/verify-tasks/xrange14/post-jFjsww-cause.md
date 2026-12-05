# Source string-copy boundary

Request post-jFjsww, entry sched_process_exec_event_submit_tail. Retained proof SHA-256: 0db34770564e56c510056bb8345c8e04d61a4af30b2c63da0e39ad0d9acc2bf8.

The retained stock-checker log first refuses B62044: R1 max value is outside of the allowed memory range, task_info_map value_size=200, source base offset52, copy index interval0..4094, maximum read offset4146. It processed487718 instructions with stack depth504. This is an abstract maximum, rather than a concrete native instruction trace.

P0x58 selects task_info_map; P0x5f calls bpf_map_lookup_elem. On its non-null path, P0x69 retains the returned pointer and P0x8a stores it at RSP+64. The next reference to that spill is P0x1f05; P0x1f0a adds52. There is no intervening read of that saved pointer or further task_info_map relocation. The entry's map-value input has no static terminating-byte invariant.

P0x1f21 initializes RCX=0. P0x1f28 compares it with4095. P0x1f39 reads one byte from RDX+RCX; P0x1f3d stores the same byte to the admitted destination. P0x1f41 advances the index; P0x1f44/1f47 continue for a nonzero byte. P does not test the remaining map extent before the next read.

At this copy entry, a map suffix without a zero in offsets52..199 makes those148 iterations continue. The next source access is at offset200, outside the200-byte value. Thus the source loop itself lacks the map-object bound needed for unconditional acceptance. A source-independent zero-byte assumption would change the represented behavior. This request remains declined with its retained B; no new generation or checker load was performed.

Evidence: /workspaces/kprog-raw/xrange13/post-jFjsww-P-full.txt, post-jFjsww-refusal.txt, post-jFjsww-source-states.json, and baseline.json. The two spill references and the sole map relocation were checked directly in the retained native disassembly. This finding concerns the per-program static map-input contract; it makes no assertion about map contents maintained by other programs.
