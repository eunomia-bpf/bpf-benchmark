# Copy/fill state diagnostic, round 83

The one permitted processing-limit diagnostic of retained B at 225c923d062e9fffded89eeb79e128cadc31ae17 is running. The existing indexed refusal stays recorded. Both named requests share that B and context: post-fg2gAp and post-vGBOlO, x86 Tetragon.

This session generated zero programs, made zero ordinary loads, and started one diagnostic capture. No new production change landed. The eight saved commits were restored in a coordinator-managed task worktree. The control-flow check passed: one selection reconstruction, two restored loads, instruction text unchanged, and zero missing successor blocks. The restored worktree was saved to /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper83-20261205T214147Z and removed at 21:41:47Z.

Source mapping is prepared from BTF line records and reconstructed generated C. Of 13,868 C debug records, 13,765 match their rendered line exactly; source-map-check.json records the remaining prologue, zero-line and three operation-line locations. Check each hotspot's line against its BTF text before attributing it to P. B572970, the prior final logged instruction, maps to P0x4458, mov WORD PTR [rdi+rcx*1],si; this is a location, not a measured state-growth cause.

Inherited accepted/total counts; no census or new verdict:

| Application/cohort | Before | After |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

Running job: diagnostic driver PID 271988, guest PID 272061, started 2026-12-05T21:38:47Z. Expected finish approximately 21:44Z from the prior runner's five-minute capture. Paths: /workspaces/kprog-raw/copyhelper83/diagnostic/{run.log,exit,full-state.log,histogram.json,summary.json,analyze.log,analyze.exit}. The driver runs analyze.py and then gzips the full-state log when histogram.json exists. The analysis uses /var/tmp/kprog-tmp/copyhelper83/source.c, which remains for that step; the 115,204,005-byte before.mir intermediate was removed after the control-flow check.

Exact next step: consume this running capture without starting another diagnostic or ordinary load. If needed, run /workspaces/kprog-raw/copyhelper83/diagnostic/analyze.py once after full-state.log exists, then gzip full-state.log after analysis. Record the hottest instructions, their differing register and stack values, and their checked mappings to P. Restore the eight commits listed in restored-commits.txt or their saved patches into a fresh task worktree, and change lowering for that measured cause while preserving P semantics and the 504-byte frame. Generate both named requests there, compare each with its copyhelper81 object using bsame.py, stop at same or retained/busy index decisions, load each reserved changed B once, and land only after a named request gains.

Blocker to selecting a new lowering change: the state diagnostic is still running. Only that job remains; the session ends under the no-wait rule. No timing or paper work was performed.
