# arm64 Tetragon size-field ownership

The named ownership step is complete. All fifteen requests retain their recorded refusals at source `fa5d6077f7c8a8ee18d2d5df72b801273a660fb8`. The named cohort remains 0 accepted / 15 refused. This session performed 15 read-only verdict-index lookups, zero generations and zero loads. Production code is unchanged.

`programs.tsv` associates each request with its retained P/B hashes, source/verification commits, verdict key and log. Fourteen requests have the P layout of post-5sOQk2; one has the layout of post-Z9ztjU. `ownership.json` records the source commits, source-file hashes, line excerpts, map shapes and both call histories. The preceding native instruction and retained checker traces remain in `kprog/results/verify-tasks/amapmath2/evidence.json`.

| Native layout | Requests | Size field | Map | Value bytes |
|---|---:|---|---|---:|
| post-5sOQk2 | 14 | exe.len at byte 25616 | process_call_heap | 25632 |
| post-Z9ztjU | 1 | exe.len at byte 6208 | execve_msg_heap_map | 6224 |

Both maps are single-element per-CPU arrays, with recorded map flags 0. Tetragon's `read_exe` passes `&exe.len` into `d_path_local`, which initializes it to `MAX_BUF_LEN` (4096). The intervening native calls are `bpf_get_current_task` and four `bpf_probe_read_user` call sites. The former returns the current-task pointer; each probe-read destination is an eight-byte stack slot. The predecessor's native trace identifies these slots separately from the map field. The calls' explicit writes therefore preserve the field.

The map FD is a separate writer capability. The kernel's per-CPU-array lookup returns the current CPU slot, while its syscall update path copies the map value into the selected CPU slots. Its RCU read section supplies lifetime protection, not exclusion against program reads. The syscall checks write permission; the verification loader creates these two maps with flags 0 and freezes only its recorded read-only ordinary-array globals. A writable FD holder can therefore update the same bytes between the native store and reload. This is a source-permitted interleaving, not an executed runtime witness or a claim about an observed application updater. Same-CPU reentry is not needed for this conclusion.

Consequently, the earlier 4096 store does not prove a 4096 bound at the later mutable-map reload under the recorded contract. Replacing the read or constraining its result from that store would require a stronger ownership guarantee. The retained checker refusals stay attached to their existing B objects. This evidence establishes the missing memory invariant; it does not establish that an observed execution of P takes the refused path.

Validation checked all 15 retained P/B file hashes, two proof groups, every relevant request map shape and all 15 indexed refusals. Raw evidence is retained under `/workspaces/kprog-raw/amapmath3/`. The unchanged task worktree was dropped. No background process remains.
