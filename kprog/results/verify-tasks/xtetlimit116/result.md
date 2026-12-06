xtetlimit116: completed regional diagnostic analysis; no production change or landing.
Counts: Tetragon 0/14 -> 0/14 retained landed acceptances; other applications untouched.
B at 7b3a5c3729 remains refused at B30564 / P0x1d30, processed 16,777,217, frame 504 B. No generation, ordinary load or repeated diagnostic in this task.
Full diagnostic terminal: max_states_per_insn 58, total_states 778,007, peak_states 3,561. The ordinary diagnostic log omits the terminal footer; the compressed full state capture contains it.
Coverage: 651,315 captured instruction visits (3.88214% of full processed count); 610,388 regional visits across 178 native sites (93.71625% of capture).
Top 21 sites: 307,120 visits, 50.31554% of the captured region. Native RSP-relative loads plus the packed Boolean store: 324,967 visits, 53.23941% of region, 1.93695% of full processed count. These figures do not establish a majority of the full 16,777,217.
Evidence: kprog/results/verify-tasks/xtetlimit116/native-region-counts.tsv and regional-evidence.json retain per-native counts, direct BTF attribution, native operands, B examples, category totals and input hashes. Category sums independently equal the region total.
Exact next step: derive saved-value/tag facts for repeated RSP-relative loads at P0x2104, 0x20b8, 0x2113, 0x20cb, 0x211d, 0x20d5 and the remaining table sites; use them with the existing packed Boolean publication for one joint lowering candidate in a fresh wt.sh worktree from the saved 7b3a5c3729 chain. Preserve comparisons, modulo arithmetic and lifetimes. Run focused cases, generate the two representatives, frame-check, compare against xtetlimit114 B, claim/load each changed B once; remaining twelve follow a gain, then land. Do not repeat the diagnostic.
Blockers: no external blocker. Production lowering, generation, comparisons and first loads remain. Capture coverage limits whole-run attribution.
Worktree saved and dropped at 2026-12-06T16:31:40Z; no background jobs remain.
Receipt commit: 5e125c4e1f78e17fbf854b9fc4c048314bd6fe17 Record Tetragon regional state counts and capture coverage (6 record files, +10480).
