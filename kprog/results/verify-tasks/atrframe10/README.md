# arm64 Tracee copy-loop interval evidence

Named cohort: post-r9Lp3W, Tracee sched_process_exec_signal. Before: 0 accepted / 1 refused. After: 0 accepted / 1 refused. Application totals remain with the coordinator census. This session performed zero generations, zero claims and zero guest loads. It completes the measured-cause endpoint in the task prompt.

The predecessor first load completed at source and verification commit 8b8645ad9e0bced1373f74108856a9508d14441a. Its B remains refused, with index key 22b2bd5118ed74dc91975b066b75eb68dbde7cba465cd13e334fde5023cccca2. load-record.json reports index_add_rc 0; the current lookup returns retained refused. The retained log is /workspaces/kprog-raw/atrframe9/verdicts-final/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W.log.gz. It records 1,687,465 processed instructions, stack depth 448 and refusal at B4471. The object frame inspection separately measures entry depth 472, rounded chain 480, with no helper frame.

## Measured instruction

B4471 reads one byte through R3. R8 is proc_info_map value size 368, offset 280. B4466 bounds the iterator to 0..4094; B4469 copies R8 to R3 and B4470 adds the iterator. The resulting largest source offset is 4374. The first position outside the source object is cursor 88, offset 368. The checker reports R3 max value is outside of the allowed memory range. refusal.txt retains the instruction window.

BTF associates B4471 with generated line 12179, KPROG_ARM64_LOAD_BYTES_OFFSET_INTO in the map-to-map copy loop. The generating branch is kprog/verifier_shaping.py around lines 2836-2851 at 8b8645ad9e. It emits a numeric iterator with limit 4095, a direct source read, a destination write and a first-zero exit. source-map.json retains the BTF association.

The native proof object has cmp x9, #0xfff at P 0xf7c; P 0xf80 exits on equality; P 0xf88 reads ldrb w10, [x2, x9]. P 0xf8c tests the byte and P 0xf98 continues on nonzero. native-loop-disassembly.txt retains these instructions. The emitted loop limit matches this native limit. The measured instructions do not establish a first-zero position within the remaining 88 map bytes. The existing refusal is retained. Truncating this loop to the map remainder would change its native byte outcomes; that transformation was not made.

## Candidate preservation

No production change landed. Candidate commits 7aaca27b14 and 8b8645ad9e remain in the repository object store and in /workspaces/kprog-raw/worktrees-saved/kprog-atrframe9-20261205T184307Z/. wt.sh drop atrframe9 saved its patches and removed the worktree after evidence collection. There are zero production and zero test-source lines in this receipt.

Raw evidence and reconstruction scripts remain in /workspaces/kprog-raw/atrframe10/. The original predecessor B, context, comparison and indexed refusal remain in /workspaces/kprog-raw/atrframe9/. No background generation, capture, load or guest started in this session remains running.
