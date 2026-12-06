xtetlimit136: full-run counters of the retained 496-byte Tetragon lowering.

Restored the saved candidate chain on master 38528665ef in the task worktree: af3c8b8e94, 4970bf24ee, de6b0fec2d, 472de2ab12, 6147fb024e, 920c946187, d14e11b789. The generator, adapter and memory-model header match d295d49346 exactly. No new production change or generation was made. The worktree was saved and removed at 2026-12-06T23:24:54Z; saved path /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit136-20261206T232454Z.

One full-run diagnostic started at 2026-12-06T23:24:26Z for retained request post-13aOPX, B at d295d4934699b97662de23855a887d90fb8e0443. Its B has 55,205 executable slots and the retained refusal has frame 496 bytes. The earlier indexed refusal remains unchanged. This diagnostic adds counters to that verdict. No ordinary verdict load, new claim, or new acceptance was recorded.

Driver PID/process group 614507, vng PID 614509, CPUs 12-15, one 16 GiB guest outside the generation memory limit. At 2026-12-06T23:24:38Z both were running and the instruction-visit probe was attached. Expected finish approximately 2026-12-06T23:32Z. Raw outputs are /workspaces/kprog-raw/xtetlimit136/diagnostic/{visits.tsv,full-state.log.gz,verdicts,exit,analyze.exit,histogram.json,regions.json,comparison.json,comparison.tsv,comparison.exit,finished.utc}. run.sh analyzes the complete counters, compresses the state log, compares all three full runs, and records completion. The diagnostic depends only on retained files under /workspaces and continues after worktree removal.

The probe counter array covers every executable B index, including implicit zero counts. Analysis verifies kernel-read errors, index-range errors, the auxiliary entry visits, and equality between the processed counter and the complete instruction-visit sum. Native attribution uses the exact retained B mapping from xtetlimit135; unmapped records remain unmapped. comparison.py groups by 64-byte native regions and retains the leading group's individual native instructions and B instruction evidence. A failed analysis is corrected against this same capture, with no repeated diagnostic.

Prior full-run counts, each totaling 16,777,217 processed visits:

| P region | xtetlimit131 | xtetlimit134 |
| --- | ---: | ---: |
| 0x1d00 | 2,723,901 | 2,285,972 |
| 0x2100 | 2,248,776 | 1,649,755 |
| 0x1f40 | 1,689,911 | 1,139,522 |
| 0x20c0 | 1,517,616 | 1,818,641 |
| unmapped | 2,892,494 | 4,082,120 |

The 131 and 134 runs reached their respective processing limits at different traversal positions. The table records their complete observed visit counts. The pending comparison includes the retained d295d49346 B before selecting another region for a production change.

Application counts: Tetragon retained landed acceptances 0/14 -> 0/14; named representatives 0/2 -> 0/2. BCC, Cilium, Katran, OTel and Tracee each have 0/0 -> 0/0 named requests. The other twelve Tetragon requests have no generation in this session. Production changes landed: none.

Exact next step: inspect diagnostic/{exit,analyze.exit,comparison.exit,finished.utc}; if complete, summarize its verdict log with coordinator/tools/vlog.py and read comparison.json plus histogram.json. If analysis failed, correct only the analysis on this retained capture. Do not repeat the diagnostic or an ordinary load of this retained B. Restore the saved chain (the original xtetlimit135 chain also remains available) through wt.sh in a fresh task worktree, then change the leading remaining mapped P region as a group using its measured native/B instruction evidence. Keep native scalar/map-value recovery and the <=512-byte frame. Run affected semantic guards, commit, generate the two still-refused representatives under the generation-only 6 GiB limit, compare each with its retained d295d49346 B using bsame.py, and use vindex claim/add before each changed reserved B's single load. A named gain enables generation of the remaining twelve and landing through wt.sh land.

The running diagnostic is the only remaining dependency for choosing the next production change. This session ends under the no-wait rule. The compiler scratch directory is empty; raw inputs, outputs, logs and identities remain on persistent storage.
