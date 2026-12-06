Proof-only migration follows the current caller export.
bbb0ba145b24364d70b75ccd7832180c77fce27a Align second STP writer suffix proof with normalized tag
4dee00bf87302af6ea1a9be28571fa8475579d24 Align second STP postindex proof with current export
3e8acfeee002c0601fd363fb06d57721086ea1e1 Align first STP temporary frames with current export
0f85d436b410dfef147189258f7406ea31b27886 Align second STP width frame with current numeric environment
c3d97514216b56ecf360d1d9fbbb034016ebfe0c Align STP source input frames with current export
Proof changes: 42 additions / 84 deletions; production changes: 0. Five proof commits pushed.
Application inventory (modules/theorems), before -> after: Cilium 568/4737 -> 568/4737; BCC 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/0 -> 0/0; Tracee 0/0 -> 0/0.
Retained scoped O1/O2/O4 witnesses: 4/1/1. New complete obligations: 0.
Generated B 0; checker loads 0; timing runs 0; new admissions 0.
Five focused builds pass: writer suffix 965 jobs; postindex 966; first-store temporary frames 968; second store 970; source frames 972.
The suffix composes 44 + 52 + 17 = 113 steps and exposes the normalized tag. The postindex retains 11 steps and 14 from its continuation.
Earlier closure attempts and first errors are retained in checks.json and compressed logs.
Ordered stage statuses (0 pass, 1 fail, null no completed status): {"closure157e": null, "full157": null, "check157": null}.
First failing obligation: None.
Background driver PID 176631; active stage closure157e; expected finish approximately 2026-12-06T00:49:23.896850+00:00; raw outputs /workspaces/kprog-raw/formal157.
Next step: Read /workspaces/kprog-raw/formal157/closure157e.rc and its log, migrate its first failing proof if present, then continue closure, full lake build and make check in order.
Receipt: kprog/formal/results/m5-m6-formal157-20261206. No task worktree created for this proof-only task.
