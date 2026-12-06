Copy/fill instruction-state capture, round 120

2026-12-06. No production change landed and no named-request acceptance was added.

Candidate commits retained in the repository object store:
- 05430cb3e5 — Restore guarded copy iterator candidate for instruction-state analysis. Restores the saved production chain through b6f9af07c0 on current master, its 12 focused test files, and two evidence-backed freeze-open rows. The production diff restores 1,633 additions and 24 deletions across two files; it introduces no new lowering beyond the saved chain. Master arm64 changes remain present.
- 8def8395da — Align legacy spill test with partial-width lifetime splitting. Three added and two deleted test lines keep the address-use rejection case while the newer mixed-width and low-width tests cover partial-width value preservation.

All 12 restored test files passed with their appropriate invocation. The qword test reports 4,864 ordered overlap/domain cases and two locked fallback cases; the byte test reports 11 recognition cases and 384 emitted-code cases. Initial command-line argument errors and the superseded partial-width rejection expectation remain in the raw logs. The corrected final web test reports five passing cases.

The retained B at b6f9af07c0 has a 512-byte frame and a recorded refusal after 16,777,217 processed instructions at B125842 / proof P0x4776 / input P0x4772. The shared index key is 3bcb7bee4960319c7fa3e9ef80ac5f9fb3ce9f8bc49eae86bc15d8684afb9b43. This session generated no B and ran no ordinary load. Its one diagnostic guest launch uses the existing xlsframe13 state_log.so against retained post-fg2gAp B and the recorded inner shapes; post-vGBOlO shares the retained indexed refusal. No indexed verdict was changed. The first shell invocation stopped before a guest launch because of an unset path variable; its corrected invocation is the single diagnostic guest launch.

Static site evidence: P0x4776 tests the two-byte residual after the qword-copy loop at P0x4752. BTF identifies its numeric iterator at B122841 and the count load at B122838: native private-stack count at RSP+32, retained bound mask 4095, iterator bound count >> 3. The iterator-derived counter has mask 511 and stride eight at B122935. site-mapping.json and loop-mapping.json retain the exact mappings. A local state split has not yet been measured; the stop instruction alone does not identify the concentration of states.

The diagnostic is running under supervisor PID 652322 (vng PID 652324; qemu PID 652348), started at 2026-12-06T06:59:55Z. Estimated finish is by 07:10Z; this is an estimate, not a measured completion. Raw output directory: /workspaces/kprog-raw/copyhelper120/diagnostic. The self-contained driver writes exit, verdicts/*.json, verdicts/*.log.gz, histogram.json, analyze.log and analyze.exit, then compresses full-state.log as full-state.log.gz. It does not depend on the removed task worktree. No generation memory limit applies to this guest.

The task worktree was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper120-20261206T070354Z. No task worktree remains. Raw logs, B, proof objects and records were retained.

Counts before -> after, retained scope without a census refresh:
- Named x86 Tetragon: 0/2 -> 0/2.
- Copy/fill cohort: 33/43 -> 33/43.
- x86 Tracee: 7/8 -> 7/8.
- arm64 Tracee: 26/31 -> 26/31.
- Named arm64 Tetragon: 0/2 -> 0/2.

Exact next step: consume this already-running diagnostic when its output exists. Check diagnostic/exit and analyze.exit, summarize verdicts/*.log.gz with coordinator/tools/vlog.py, then read histogram.json to name the instruction-state concentration and differing register/stack domains. Map the measured concentration to P0x4752 and P0x4776 as appropriate; do not infer it from the final stop alone. If analysis failed, repair and rerun only analysis over the retained full-state log, with no further load of this B. Restore 05430cb3e5 and 8def8395da in a new wt.sh task worktree, implement a semantics-preserving lowering for the measured state split with at most 512-byte frames, regenerate the two named requests under separate 6 GB generation limits, compare with bsame, and load only newly reserved changed B once. Land on a named-request gain; otherwise record the measured cause and save/drop.

Blocker to the remaining lowering step: the first diagnostic capture has not completed. The no-wait rule ends this session with its job and analysis driver recorded. No state-split claim or new checker verdict is made.
