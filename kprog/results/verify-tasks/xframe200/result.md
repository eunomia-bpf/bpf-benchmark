Production candidates (unlanded):
9ec115ce3b Consume exact numeric copy positions under proved native masks (restores b6e8daf711 on master93d16b2012).
563cb3f094 Express masked copy continuation with the native unsigned condition.
The native memory operations, arithmetic, CMP flags, native fallback, and existing count proof remain. The continuation compares 8*j+16 <= captured_count, equivalent to the native unsigned latch. Fifteen focused tests passed, including exhaustive 12-bit counts and uint32 boundary positions.

Completed predecessor verdict: B at b6e8daf711 refused after16777217 processed instructions, first refusal B38766/P0x155b. Frame480+0, rounded480; bsame different; one indexed load, claim1 reserved, add0. The prior e29f6e9d57 verdict remains refused at B39132, processed16777217, frame488+0, rounded512. No baseline or accepted B was loaded again. Verification source commit42fcceacadeccb063f960d8a1beeaca6b036c403.
The retained capture at B31409/P0x13f6 observes218 visits with R1=0/1. The new candidate expresses the native continuation directly instead of evaluating CF|ZF for the loop edge; the native flag writes stay present.

Counts on landed source: Tetragon named0/33 ->0/33; Tracee named0/19 ->0/19. Candidate verdict pending.
xframe199 was saved and dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xframe199-20261207T161659Z.

Background pipeline PID1754301; generation PID1754302. Raw output /workspaces/kprog-raw/xframe200/. Generation uses task worktree563cb3f094, CPUs8-19 and6GB; guest load runs outside that limit. Expected finish about2026-12-07T16:45Z, depending on compiler/checker duration.
Task worktree /var/tmp/kprog-worktrees/kprog-xframe200 was created16:17Z; land/drop before19:17Z (3h TTL).
Exact next step: after pipeline1754301 exits, read generation.exit, load.exit, bsame.log, candidate-layout.json, claim.log and load.json. Summarize the new load with coordinator/tools/vlog.py. Do not regenerate or repeat a claim/load. The driver compares against b6e8daf711 bytecode, branches on bsame's printed word, skips rounded chains above512, stops on retained/busy claims, and loads changed reserved B once. If the named request gains, land xframe200 with wt.sh land; otherwise record the refusal and P mapping and save/drop xframe200 with wt.sh drop. Commit the completed receipt, update this result, and remove finished compiler intermediates while keeping raw logs and evidence. Keep /var/tmp/kprog-tmp/xframe198/mapping for P reconstruction until used.
Blocker: generation and conditional first-load pipeline are running; only waiting remains.
