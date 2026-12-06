atetframe202: completed the aaeeed4b20 generation/preparation outcome and recorded frame evidence.
Production candidate aaeeed4b206430617babf14d3dd25bf39db8b0b1: Reduce ordered stack-release groups to eight bytes (unlanded, retained).
Generation exit 0; preparation exit 1: direct frame 592 B, 80 B above the 512 B route.
First excess B280/-536 maps to P0x4c; first deepest B58511/-592 maps to P0x628.
Ordered MIR: 19 ordinary stack objects, 52 spill slots, 592 B total; 3,882 final direct accesses below -512.
Comparison: different from the retained B. Claims 0; loads 0; no Spark dispatch; no new checker verdict.
B at 8d967d155b keeps its refusal at B159438/P0x1590, processed 16,777,217, direct frame 512 B.
Tetragon named cohort 0/1 -> 0/1; BCC/Cilium/Katran/OTel/Tracee each 0/0 -> 0/0.
No production change landed. Predecessor worktree saved and removed through wt.sh drop atetframe190.
Saved records: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe190-20261206T182907Z.
Exact next step: restore aaeeed4b20 in the next task's worktree, inspect ordered-MIR spill lifetimes and reduce release-lowering spills by 80 B without changing byte-input or tag-reset semantics; run focused tests, generate only post-BZEDvA and measure <=512 B before comparison/claim/first load.
Blocker: eight-byte grouping produces a 592 B direct frame. No jobs remain running.
Receipt: kprog/results/verify-tasks/atetframe202/README.md; raw evidence /workspaces/kprog-raw/atetframe202/.
