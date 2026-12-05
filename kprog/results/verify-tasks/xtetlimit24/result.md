Candidate: 8d942ae052 Preserve scalar metadata facts across full-width reloads (saved, unlanded).
Tetragon named cohort: 0/14 -> 0/14 accepted; 1 shared B generated, 1 indexed first load.
Previous offset refusal passed; new verdict refused at processing limit, processed=16777217, last B63428, P0x22fc, stack=512.
Candidate saved: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit24-20261205T211747Z; task worktree removed.
Raw outputs: /workspaces/kprog-raw/xtetlimit24/.
Running diagnostic driver PID 245815; expected finish ~2026-12-05T21:22Z; output diagnostic/full-state.log, histogram.json, diagnostic-summary.json, exit, analyze.exit.
Exact next step: collect and analyze that capture once, gzip the full log, restore 8d942ae052 in an authorized task worktree, and preserve scalar offset and tag facts while reducing states at the measured hotspot. Compare any regenerated B against this receipt's object before claiming a first load. Do not reload retained B for confirmation.
Blocker: processing limit; no acceptance gain, so no landing.
