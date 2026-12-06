Tetragon accepted 0/14 -> 0/14; refused 14/14 -> 14/14. No new B, ordinary load, or landed production change.
One diagnostic of retained B at 9f281725ed is running: driver PID 516008; qemu PID 516077; started 2026-12-06T05:07:53Z; estimated finish 05:25Z.
Output: /workspaces/kprog-raw/xtetlimit67/diagnostic/{histogram.json,analyze.exit,exit,full-state.log.gz,verdicts/}.
Restored candidate commits d0c3f23e80, 4812619b5d, dbe19d06fe saved in /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit67-20261206T051145Z; worktree removed. Thirteen negative premise checks pass.
Exact next step: collect the existing diagnostic's hot instruction/state differences and P mappings around B37223-B37237; keep its indexed ordinary refusal. Continue the measured second reduction lowering (mode r13d, initializer P0x21ba-P0x21ec, bounded memset P0x2224, publications P0x227b/P0x22c2/P0x230a/P0x2349, reduction P0x234d-P0x2371), then generate, bsame, claim/load changed B once, and land on named gains. Do not repeat the diagnostic.
Blocker to selecting the measured change: diagnostic output pending. No waiting session remains after this handoff.
