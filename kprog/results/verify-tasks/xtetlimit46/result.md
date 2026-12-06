No production change landed. Restored seven saved candidates and saved/removed the task worktree.
Tetragon: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Retained candidate: 3f2464af8d; refused B39262 after 16,777,217 processed; frame 504 B (rounded 512 B).
Shared-index lookup: retained refused verdict. New generations: 0. New ordinary loads: 0.
One diagnostic capture running: driver PID 175809; guest PID 175833; started 00:33:13Z; expected finish about 00:39Z.
Outputs: /workspaces/kprog-raw/xtetlimit46/diagnostic/{exit,analyze.exit,histogram.json,summary.json,full-state.log.gz,verdicts/}.
Next: inspect capture outputs and record hotspot instruction/native mappings and differing state values; restore saved candidates, implement the measured lowering fix, generate, bsame, claim/load once, then land on gain.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit46-20261206T003524Z.
Blockers: no infrastructure blocker observed; capture results pending. Session ends under the no-wait rule.
