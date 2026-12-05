# arm64 Tracee producer and input-contract evidence

Completed the producer-contract step for post-r9Lp3W. Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Application-wide counts remain with the coordinator census. Zero generations, claims, guest loads, production changes or test-source changes.

The retained B at 8b8645ad9e0bced1373f74108856a9508d14441a remains refused. A read-only index lookup returned retained refused under key 22b2bd5118ed74dc91975b066b75eb68dbde7cba465cd13e334fde5023cccca2. The retained first load processed 1,687,465 instructions and stopped at B4471. Native P sets the source to proc_info_map +280 at 0xf68 and reads at 0xf88 with the 4095-position guard at 0xf7c/0xf80. The map value is 368 bytes: 88 remain. The earlier instruction window and B mapping remain in ../atrframe10/.

## Producers

The source field is interpreter.pathname, a 64-byte array (types.h:272,313), followed by the 24-byte file identifier. It has no pathname-length member. init_proc_info_scratch (common/context.h:72-86) zeroes the full process value before BPF_NOEXIST insertion. trace_load_elf_phdrs (tracee.bpf.c:4585-4605) calls bpf_probe_read_kernel_str with sizeof(pathname), 64. The native helper (native-helpers.h:237-257) writes a zero on early termination or at the final destination byte; its non-kernel-source branch zeros the destination. The fork path (tracee.bpf.c:664-675) copies an existing parent value. These producer paths preserve a terminating byte within the pathname for a closed initialized producer history. This is positive producer evidence, rather than evidence that those producers generate an unterminated pathname.

## Admitted input

sched_process_exec_signal looks up an existing proc_info_map value at tracee.bpf.c:7403 and initializes only on a null result. Native P branches past initialization at 0x514 for an existing value, as recorded in ../aplimit4/source-evidence.json. The request metadata and retained context specify map type, dimensions, flags and globals; they supply no process-value contents, pathname predicate, producer-history proof or writer restriction. proc_info_map has map_flags 0 and value_offset null. verify_guest.py:30-44 recreates that shape, initializing only separately recorded global array values. It supplies no field-content invariant for this mutable process map.

Consequently the consumer's per-program input contract does not guarantee a zero within the remaining 88 bytes. The source loop's numerical bound remains 4095. The existing source-interval refusal stays recorded with that P and contract. The ordinary application's intended producer history and the per-program admitted input are distinct proof obligations; this receipt does not claim that an ordinary producer creates an out-of-range read. A source extent clamp would impose an additional stopping condition for admitted existing values, so no such change was made.

producer-evidence.json records the inspected commit, source hashes, candidate comparisons, map contract and retained B identity. source-evidence.txt contains the focused source windows. The live read-only index response and recording script remain in /workspaces/kprog-raw/atrframe11/. No candidate worktree, background process or new B was needed for this evidence endpoint.
