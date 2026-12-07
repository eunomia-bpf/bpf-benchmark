Diagnostic collection and instruction-counter coverage

Request: arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz (Tracee).
Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain with the coordinator census.

B at 8223ea2e2ddcc20b39c2e8b45f7303258dae3da3 retains its indexed refusal: B32955, 16,777,217 processed instructions, frame 376 bytes. Verification source commit: 8223ea2e2ddcc20b39c2e8b45f7303258dae3da3. Read-only index lookup matched the existing agenerr126 verdict. This session generated zero requests, made zero load claims and performed zero loads.

The agenerr128 diagnostic arrived and its postprocessor completed. The retained rotating log contains 823,469 instruction visits at 20,830 distinct instruction slots. instruction-counts.tsv.gz contains one row for each of the 35,738 B slots; zero denotes no observation in this retained tail, rather than zero visits over the entire load. The captured-visit count divided by the processed count is 4.908%.

Three largest P regions in the retained tail: P0x2d44 75,394 (9.156%); P0x3a94 43,200 (5.246%); P0x3a80 36,552 (4.439%). These shares use 823,469 captured visits as their denominator. Header instructions inherit the preceding generated-source BTF P anchor within the same section; generated-source records without a line number stay unmapped. These are tail-region measurements, not a whole-run ranking.

P0x2d44 includes the bounded byte-copy loop. B19686..B19692 each appear 2,701 times in ARM64_SIM_L_TAG_SET(index, tag), verifier_range_shaping.h:230. At B19686 the recorded R4 intervals include 0..7 and 8..15, with R9 equal to 0 or 8. The terminal transfer at B32955 remains associated with P0x3540. collection-evidence.json and histogram-summary.json retain the mappings, visits and state examples.

Collection limitation: the 1,073,741,823-byte rotating state buffer starts mid-state and ends at the final refusal. The capture implementation writes that returned buffer after the load; it emits no separate whole-run instruction counters. The omitted earlier visits cannot be recovered by postprocessing. The required whole-run three-region ranking therefore remains unavailable. The production lowering step was not started from an assumed whole-run ranking. No candidate was changed, no worktree was created, and nothing was landed.

Collection server PID 745552 was checked against /workspaces/kprog-raw/agenerr128/server.py and stopped after the archive and analysis.done existed. No background job remains from this task. Raw archive and logs remain under /workspaces/kprog-raw/agenerr128/; analysis and counters are under /workspaces/kprog-raw/agenerr129/.

Exact next step: continue the compiler task from the retained tail measurements, explicitly retaining their coverage. In one next-task worktree on current master, restore the saved 8223ea2e2d prerequisites without replacing subsequent master changes, inspect the tag-update lowering shared by the P0x2d44 copy loop and P0x3a94/P0x3a80 partial stack stores, and implement a semantics-preserving change across that measured tag-update class. Keep the frame at most 512 bytes. Generate only post-xKDiTz, compare against the retained 8223ea2e2d B with bsame.py, then claim/load/add a different B once in a 16 GiB guest. A compact counter collector for a future permitted diagnostic must emit counters independently of the rotating state log. Do not reload this B for a verdict or repeat its diagnostic.
Blocker: whole-run visit counters were not emitted by the completed diagnostic. The retained tail and indexed refusal are preserved with their exact scope.
