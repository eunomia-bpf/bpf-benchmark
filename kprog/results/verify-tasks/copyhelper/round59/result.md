# Copy/fill peak-slot allocation evidence

The named step finishes with the four frame causes recorded. Production changes and landings: zero. Source candidate 97479ebf4b was inspected without modification. No B was generated, compared again, claimed or loaded in this session. The four earlier B retain their earlier measurements and verdict records. Previously accepted requests had zero generation and zero reload.

The completed round58 x86-webs.json diagnostic reports frames 1080/528 B for each Tetragon request and 728/528 B for Tracee, respectively before/after narrowing the split reaching-definition components. All seven named *webs*.llc.log files are empty, with the six x86 variant return codes recorded as zero in x86-webs.json. These are allocation diagnostics, with zero checker loads.

| Architecture/application | Request | Main/helper frames at 97479ebf4b | Rounded chain | New loads |
| --- | --- | --- | ---: | ---: |
| x86 Tracee | post-3EJcuD | 520 B, one function | 544 B | 0 |
| x86 Tetragon | post-fg2gAp | 528 B, one function | 544 B | 0 |
| x86 Tetragon | post-vGBOlO | 528 B, one function | 544 B | 0 |
| arm64 Tracee | post-rLjXt6 | 536/40 B | 608 B | 0 |

These frame measurements come from round58/frame-evidence.json.gz, not a new run. The actual retained x86 objects have one function; the arm64 object includes its 40 B helper. All four rounded chains exceed 512 B.

## Values, live ranges and allocation constraints

slot-trace.json.gz records every peak-cell access, its machine block and instruction position, and the physical-register definitions reaching every register store. A coalesced cell holds several independent values over its lifetime; the record enumerates them instead of assigning one source variable to that cell. Each live range is represented by its complete set of live-in block IDs. The interval below is only the numeric envelope of those IDs, not a contiguous execution interval. The analysis uses the allocator's conservative full-cell model, including full 32-bit stores for 4 B cells.

| Request | Input slot / allocated offset | Accesses | Live-in blocks | Block-ID envelope | Other eligible cells with interference |
| --- | --- | ---: | ---: | --- | ---: |
| post-fg2gAp, post-vGBOlO | 341 / -528 | 3 | 2694 | 21526..48730 | 64 of 64 |
| post-fg2gAp, post-vGBOlO | 362 / -520 | 13 | 195533 | 0..200861 | 64 of 64 |
| post-fg2gAp, post-vGBOlO | 360 / -512 | 34 | 11218 | 21526..198452 | 64 of 64 |
| post-3EJcuD | 617 / -520 | 736 | 11377 | 25879..47210 | 61 of 61 |
| post-3EJcuD | 616 / -512 | 460 | 43641 | 1..47210 | 61 of 61 |
| post-rLjXt6 | 345 / -536, 4 B cell | 26 | 181 | 1048..1565 | 38 of 38 |
| post-rLjXt6 | 343 / -528 | 155 | 2441 | 0..2864 | 38 of 38 |
| post-rLjXt6 | 342 / -520 | 91 | 1684 | 0..2840 | 38 of 38 |
| post-rLjXt6 | 341 / -512 | 126 | 1705 | 0..4804 | 38 of 38 |

interference-init.json.gz records the exact production reuse_frame_storage graph on the retained packed x86 and ordered arm64 MIR. The graph contains 65 eligible cells for Tetragon, 62 for x86 Tracee, and 39 for arm64 Tracee. Each listed peak cell already interferes with every other eligible cell before the conservative initialization guard adds edges. Recoloring these already-coalesced cells therefore cannot merge a peak cell with another cell. Splitting earlier value lifetimes or recomputing values remains a separate transformation. The two Tetragon requests have matching peak accesses and live sets; their retained executable equivalence is recorded in round58.

The initialization guard independently marks Tetragon slot 362 and arm64 slots 341/342/343. Slot 362 mixes full-width stores/loads with later low-half stores/loads. The graph's initialization marker is a conservative allocation constraint, not a new program semantic verdict. The existing source-context associations for every peak access remain in round58/source-evidence.json.gz.

## Slot 341 first

In both Tetragon requests, block 21525 saves r8 to slot 341 and blocks 22480/48730 restore it. Reaching definitions are r8 = r4 in block 21468 and r8 = r6 in block 21462. Tracing COPY instructions gives five non-copy definitions: loads from slots 347 and 345; an ordinary memory load and a volatile slot-285 load around P offset 0x970; and the zero-valued branch of that earlier load. Their instruction and source contexts are in slot341-value.json.gz.

The selector follows the unsigned comparison around P offset 0x12ce. Machine blocks 21456/21458 conditionally add the address base from slot 342 before block 21459 compares the operands. Blocks 21462/21468 select the unadjusted values. The complete selector blocks are retained in slot341-value.json.gz; treating this as a plain minimum of the two raw slots would omit those adjustments.

intervening-stores.json.gz enumerates stores in the CFG corridor from the save to each restore. There are zero stores to slots 345 or 347 in either corridor. Slot 285 has seven stores on the first corridor and nine on the second; one is block 21729's immediate-zero store. Re-reading slot 285 is consequently not an established reconstruction of the saved value. Corridor membership is a CFG observation, not a claim that every such path executes.

## Counts and continuation

Inherited cohort counts before -> after: copy/fill 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8; x86 Tetragon 0/2 -> 0/2; arm64 Tracee 26/31 -> 26/31; arm64 Tetragon 0/2 -> 0/2. This session adds zero acceptances and is not a new census.

The unchanged task worktree was dropped with wt.sh drop copyhelper58 after its diagnostics completed. Its candidate commit is saved in /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper58-20261205T132530Z/. No background generation, allocation diagnostic, guest or claim remains active.

Exact next step: start from slot341-value.json.gz and intervening-stores.json.gz. Establish whether every incoming r4 alternative at block 21468 equals the preserved slot-347 value; then recover the original selector including its tags and slot-342 base adjustment at the two restores. Only a proven reconstruction can replace the slot-341 spill. One removed 8 B cell alone would not bring the 528 B Tetragon frame to 512 B, so the next candidate must also shorten or split another peak lifetime. For Tracee and arm64 start from the per-store reaching definitions and full live sets in slot-trace.json.gz, rather than recoloring the final universal-interference peak cells.

Exact retained MIR starts:
- /var/tmp/kprog-tmp/copyhelper58/x86/x86_kvm_corpus_20261201_164031_677736-post-fg2gAp/generated/trusted_x86.bpf.packed.mir
- /var/tmp/kprog-tmp/copyhelper58/x86/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD/generated/trusted_x86.bpf.packed.mir
- /var/tmp/kprog-tmp/copyhelper58/arm64/arm64_qemu_corpus_19700101_000002_713901-post-rLjXt6/generated/trusted_arm64.bpf.ordered.mir

Diagnostic scripts and uncompressed outputs remain under /workspaces/kprog-raw/copyhelper59/: trace.py, graph-init.py, value.py and intervening.py. Their source module was candidate 97479ebf4b. The blocker is the still-over-bound frame layout; no fitting faithful replacement was implemented in this step. After a source change, generate only the remaining named requests, compare B with bsame.py, and claim/load each fitting changed B once before landing.
