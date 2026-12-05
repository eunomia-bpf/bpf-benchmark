# Tracee arm64 comm producer and tail-entry contract

Named request: post-LZV15h, sched_process_exec_event_submit_tail. Tracee named counts remain 0 accepted / 1 refused before and after. Application-wide totals belong to the coordinator census. Production changes, generations, new loads and diagnostic captures: zero.

The source object is task_info_t.context.comm, char[TASK_COMM_LEN], with TASK_COMM_LEN=16 (types.h:22 and vmlinux_missing.h:55). The recorded task_info_map value has 200 bytes; the native consumer uses offset 52. Thus comm occupies bytes 52..67 and 148 bytes remain in the map value from that pointer.

Producer routes inspected in the application C sources:

- common/context.h:89-103 zeros scratch->task_info and inserts the entire value with BPF_NOEXIST. On a newly created task entry, init_program_data calls init_task_context at context.h:165.
- init_task_context at context.h:28-67 clears comm and invokes bpf_get_current_comm with sizeof(comm). Existing-entry refreshes also call it from tracee.bpf.c:85 and :225, and common/probes.h:181. The helper declaration documents NUL termination on success and zero filling on failure (vendor/libbpf/src/bpf_helper_defs.h:397-409).
- tracee.bpf.c:4609 refreshes the cached pre-exec comm with bpf_get_current_comm and sizeof(comm).
- common/buffer.h:711-713 initializes an event task context and copies the entire context into task_info through bpf_probe_read_kernel. common/filtering.h:187 aliases the event task context; :304 optionally refreshes that context's comm with bpf_get_current_comm.
- tracee.bpf.c:643 copies the parent's entire task_info to a child entry with BPF_ANY. This propagates the existing comm bytes rather than establishing a fresh input constraint.

The exec producer calls init_program_data at tracee.bpf.c:1404 and reaches the prog_array_tp tail call at :1482. The consumer entry begins at :1490 and calls init_tailcall_program_data. That function reopens task_info_map using event_data_map's host_tid (context.h:229); its successful path checks map lookup results, with no comm-content test or producer certificate. The comm consumer is tracee.bpf.c:1522.

The request metadata describes task_info_map as a mutable LRU hash, key size 4, value size 200, map_flags=0. It provides map shapes and globals, without initial comm contents or a terminating-byte precondition. The recorded verification context has the same map shape. A successful helper write establishes termination for the bytes it writes; that producer observation is not an invariant attached to every map value admitted by this independent tail entry. The source declaration also supplies no read-only restriction on this map.

The selected native proof object's P0xa6c forms map+52. P0xa80 compares the index against 4095; P0xa8c reads a byte and P0xa9c continues for a nonzero byte. native-consumer.txt records the 18-instruction span. The first offset outside comm is index 16; the first offset outside the map value is index 148. These are static suffix bounds, not a runtime reachability claim.

Retained B at 2cd528a990e0bd682dfe1f747d1593a8af11a749 remains refused at B5244/P0xa8c. Its recorded range is map offset 52 plus index 0..4094; the checker processed 729206 instructions. source-evidence.json preserves its existing excerpt, identity, context and source spans. The original log was summarized read-only, with no reload.

The current per-program input contract does not guarantee a terminating byte inside comm or the remaining map bytes. Bounding this native scan by either size would change its reads for inputs admitted by that contract. The refusal stays recorded as a source-input semantic cause. This is the task's producer-evidence endpoint; no lowering candidate is justified by these inputs. The design's direct map-pointer correspondence is retained (kprog/docs/design.md:525-528).
