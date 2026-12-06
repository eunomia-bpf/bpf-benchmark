# Full-run instruction-count evidence

One diagnostic of request `post-13aOPX`, B at saved commit `0ea653a4fb1c1bf2ad596c53fb121a6c0e29c580`, completed at 2026-12-06T17:31:32Z on CPUs 8–11 in the existing 16 GB x86 guest. Driver exit 0; completed analysis exit 0. The checker refused at processed 16,777,217, frame 504 B, last logged B30564 / P0x1d30. Its terminal state statistics match the retained diagnostic: max_states_per_insn 58, total_states 778,007, peak_states 3,561 and mark_read 0. The indexed ordinary refusals remain with their original B and records.

The read-only observer counted all processed instructions, including state-cache pruning and the final limit increment. Raw process counters total 16,777,221 across 7,661 B indices. They include four auxiliary entry visits: B0 and B1 each have raw count 3; their target instructions are straight-line stores without branch or pseudo-call ingress and execute once each. `analyze.py` checks the encodings and every direct edge, separates those extra visits, and obtains exactly 16,777,217 target visits, matching the final processed counter and independent terminal statistics. Read and range error counters are zero. `visits.tsv` retains the original counters; `histogram.json.gz` contains normalized target counts. The initial strict-sum assertion exit 1 is preserved beside the successful completed analysis, with no further load.

Full-run native attribution uses the retained BTF map, distinguishing direct records from nearest preceding native records. Stack restores account for 7,170,839 visits and stores for 1,560,504: together 8,731,343, or 52.0429% of the run. P0x1d00–P0x2400 accounts for 15,175,079 visits (90.4505%); 27 native sites account for 8,465,481 visits (50.4582%) across the whole run.

| Native site | Full-run visits |
| --- | ---: |
| P0x1d30 | 978,960 |
| P0x2104 | 524,606 |
| P0x1cfa | 522,688 |
| P0x20b8 | 416,493 |
| P0x1f5b | 377,720 |
| P0x211d | 353,208 |
| P0x1f53 | 346,612 |
| P0x20cb | 338,491 |
| P0x2113 | 338,491 |
| P0x20d5 | 323,774 |

The largest site P0x1d30 is the native indexed four-byte publication; its generated arithmetic/move operations account for 913,696 visits and frame loads for 65,264. P0x2104, P0x1cfa and P0x20b8 all restore r9 from the same fixed frame cell, with mixed generated arithmetic, control and memory work. P0x1cfa contributes 522,688 visits and adds a priority site outside the previous regional boundary. These measurements establish the combined restore/publication lowering as the next implementation target. `diagnostic-summary.json` retains native operations, generated categories and top B encodings for the 27 majority sites; `native-counts.tsv` lists every mapped site.

This task reaches the requested measured-cause completion condition. It made no production change or landing, generated no candidate and performed no ordinary reload. Tetragon retained landed acceptances are 0/14 before and after; other applications were untouched. Both representative index lookups retain refusal. The temporary worktree was saved and dropped. Raw outputs, the compressed state log and observer products remain in `/workspaces/kprog-raw/xtetlimit121/diagnostic/`; kernel/image and observer identities are pinned in `identity.json`. No background jobs remain.

The next implementation restores the saved candidate's equivalent lowering on current master in a fresh task worktree and changes the measured fixed-frame restore and packed-publication paths together, including P0x1cfa. The proof must preserve native comparisons, modulo-2^32 arithmetic and stack lifetimes, with frame at most 512 B. Generate only the two refused representatives, compare with bsame, claim changed B, load each reserved canonical B once and reuse a retained cross-request match; land a named gain. The full-run measurement is retained and needs no further diagnostic.
