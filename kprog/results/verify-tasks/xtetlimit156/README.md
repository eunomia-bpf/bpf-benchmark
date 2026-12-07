# Tetragon count cache continuation

The pipeline at 48db5d7fa7 completed with both representatives refused. Tetragon remains 0/14 accepted; representatives remain 0/2. Other applications are outside this task. No production change landed.

| B source commit | Processed instructions | First refusal | Native operation | Frame |
| --- | ---: | --- | --- | ---: |
| ee04bcff35 | 7,462,611 | B12339 | P0xce4 | 488 B |
| a1e1e6c7a2 | 11,508,992 | B12528 | P0xce4 | 496 B |
| 48db5d7fa7 | 7,241,861 | B16896 | P0xce4 | 496 B |

The last row is the predecessor's indexed first load of post-1O5BCt. Both generated representative objects differ from their retained predecessor objects according to bsame.py. post-13aOPX encountered the same reserved key during that pipeline; this session used read-only lookup and retained the matching refused verdict. No claim or load was repeated. The launcher source is 48db5d7fa7; verify_guest.py source is 42fcceacadeccb063f960d8a1beeaca6b036c403. verify-identity.json preserves file identities.

P0x62b stores the count at stack-map offset 120 (B2290) and saves its U32 representative at native frame offset -152 (B2292). P0x62f writes the disjoint byte at offset 124 (B2336). P0xb3d retrieves the count from -152 (B11250) with the U32 tag still present. The count cache now survives that byte write.

The count is already uint32 [0,0xffffffff] at its P0x62b store. B2282 loads process_call_heap offset 25616 as that interval; its optimized debug attribution is P0x61f and B2283 consumes it at P0x624. P0x45b/B970 earlier writes 4096 to that field. At P0xce4/B16896 the buffer_heap_map pointer has an unbounded variable offset. This receipt records the ordinary static rejection and introduces no range premise.

The predecessor's named-cell and array-cell fixtures each passed 4,097 dynamic value cases and 5,280 interval/width cases. Those results remain at /workspaces/kprog-raw/xtetlimit155/subword-check.txt and subword-array-check.txt. This session performed zero generations, zero claims and zero loads.

The completed predecessor worktree was saved and dropped at 05:03:55Z. Candidate commits 88847f484f, 90dd5f38f0 and 48db5d7fa7 remain unlanded in the object store and saved patches under /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit155-20261207T050355Z. Compiler scratch was removed after evidence extraction. Raw logs and B objects remain under /workspaces/kprog-raw/xtetlimit155/; analysis remains under /workspaces/kprog-raw/xtetlimit156/.

Next step: trace writes, helper effects and aliases of process_call_heap offset 25616 between P0x45b and P0x624. Preserve a source-established field/cursor relation only where those effects justify it, then generate the two still-refused representatives from a fresh task worktree, compare with the retained objects and load each changed B once through the index protocol. No background job or external blocker remains.
