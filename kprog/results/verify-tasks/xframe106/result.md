Processing-limit capture started for retained post-0s9h2j B at 1dfb826b88. Indexed refusal unchanged: 16777217 processed, B159811; zero ordinary loads and zero regeneration. Layout remains 674285 slots, 496+0 B frame, rounded chain 512 B. Full histogram pending. Retained tail mapping is recorded without a state-growth conclusion.

Counts unchanged: Tetragon named 0/33, application 68/116; Tracee named 0/19, application 132/165. Restored candidate head 4d367764a7; no production edit; worktree saved and dropped at path in raw drop.log.

Running: driver PID 68500, vng PID 68503, QEMU PID 68531. Raw /workspaces/kprog-raw/xframe106/diagnostic/, estimated finish 2026-12-06T10:58:03+00:00. Automatic outputs: exit, analyze.exit, histogram.json, full-state.log.gz; summary /workspaces/kprog-raw/xframe106/diagnostic-summary.json.

Exact next step: after capture/analysis completion, commit the mapped state histogram and measured cause. Correct analysis on the same capture if needed, without recapture or ordinary reload. Then restore the saved candidate chain, fix measured state growth preserving semantics, generate under 6 GiB, bsame compare, claim/load/add each changed B once, and land on named gain. Keep slots <1048576 and rounded chain <=512 B. Blocker: full-state diagnostic is still running; no other independent work remains.
