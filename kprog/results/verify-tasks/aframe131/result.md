aframe131: completed arm64 retained-B state capture

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Tracee named cohort before: 0 accepted / 1 refused. After: 0 accepted / 1 refused.
Other applications: zero generations and loads; application totals remain with the coordinator census.
B at 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971 retains its indexed refusal: 16,777,217 processed instructions, 440-byte stack, first refusal B14381 / P0x21d0.
This session generated zero B and performed zero ordinary verdict loads. One separate logging-only capture of that retained B completed; its SHA256 is 1205e238077debd5d31d032b98ed66bdc576eae838d8045a30ecb2a1503f7351. The capture changes only logging arguments and leaves the indexed verdict attached to its B.

The rotating 1,073,741,823-byte log buffer contains 677,211 instruction visits across 8,636 distinct B indices. The histogram covers the allocated buffer, including bytes beyond embedded NULs; it is not the full chronological checker trace.
The leading individual indices are B19067/B19069, 1,640 visits each, mapped to P0x36d4 (ldr x9, [x9]). B19114 and B19121 have 1,490 visits each at P0x36fc; B19121 maps to the 32-bit load at P0x36fc and retains differing scalar-state samples in instruction-evidence.json and state-summary.json. The 80 sampled R3 values and 80 sampled R6 values each reduce to one interval description when scalar identity numbers are normalized.
Aggregated generated instructions attributed to P0x2e04 (bpf_probe_read_user) account for 25,027 visits; P0x332c (byte copy-tail store) accounts for 21,627; P0x3318 (halfword copy-tail store), 21,504. These are measured repeated-checking sites, not an isolated sole cause of the processing limit.
P0x21d0 accounts for 17 visits over eight captured indices; B14381 itself occurs three times. The earlier stop location therefore does not establish a dominant checking site.
All 3,407 generated-source BTF records match the retained rendering, with zero mismatches. The retained native-source-locations.json and btf-source-ranges.json support the mapping. analysis-summary.json lists the leading native ranges and the selected P0x21d0/P0x3318/P0x332c ranges; histogram.json and instruction-visits.tsv.gz retain the per-instruction counts.

The candidate chain restored cleanly in the task worktree and passed whitespace checking. No new production change was made or landed. The worktree was saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-aframe131-20261206T012635Z.
Raw archive: /workspaces/kprog-raw/aframe131/aframe131-diagnostic-result.tar.gz. Full state log: /workspaces/kprog-raw/aframe131/diagnostic/full-state.log.gz. Capture identity, scripts, histogram, mappings and analysis output remain in /workspaces/kprog-raw/aframe131/.
Spark driver PID 1804052 and guest PID 1804059 have exited (relay aframe131-4). Workspace analysis PID 233195 has exited. The transfer server PID 227558 was stopped after upload. No background jobs remain.

Exact next step: restore the saved chain in a fresh task worktree. Inspect the generated scalar-read dispatch mapped to P0x36d4/P0x36fc and the repeated inline copy-tail stores at P0x3318/P0x332c, using instruction-evidence.json, histogram.json and analysis-summary.json. Select a semantics-preserving lowering change for these measured repetitions; keep native load/store ordering, metadata and byte outcomes. Open affected frozen paths with this evidence, implement and commit, generate only this still-refused request, compare with the retained B using bsame.py, and claim each changed B before its one stock-checker load. Land only if the named cohort gains. No further diagnostic capture of this retained B is needed.
Blocker: the named request remains refused at the processing limit; no new lowering or accepted candidate has been established. This session completes the prompt's instruction-evidence measurement endpoint.

Initial handoff receipt: 84cf4a5ff65742246a720b18e17b966c403a609a, Record retained arm64 request diagnostic handoff. This completion records the subsequently uploaded and analyzed capture.
