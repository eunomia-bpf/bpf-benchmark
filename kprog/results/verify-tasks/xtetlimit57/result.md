Candidate commit (saved, not landed): 21fa46ce4a935b831d8d7f92bf1d59d97e58191e Canonicalize dead upper byte lanes during x86 specialization.
Production landed in xtetlimit57: none. Tetragon named group accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
B at 21fa46ce4a: indexed refused, 16,777,217 processed instructions, first refusal B38037/P0x2361 (branch to P0x236b); frame 504 B rounded 512 B. Verification source commit c65d03ba6587a59916d4e33853e8757c12664b10.
Generation exit 0; bsame different; initial claim reserved; first load indexed once. This session generated and loaded zero B. B at 92dcc3c834 retains its earlier refusal B32524/P0x20cb.
Saved and dropped xtetlimit56: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit56-20261206T025747Z. Removed completed scratch compiler products, preserved scratch records and all persistent evidence. Worktree removed; pipeline PID 369323 exited at 02:51:28Z; no background jobs remain for this step.
Evidence: /workspaces/repository/kprog/results/verify-tasks/xtetlimit57/; raw evidence /workspaces/kprog-raw/xtetlimit57/; retained first load /workspaces/kprog-raw/xtetlimit56/load/.
Exact next step: inspect interval and flag-state joins feeding retained candidate B38037/P0x2361; if needed, take its permitted single processing-limit diagnostic capture, then implement a semantics-preserving change supported by that evidence in a fresh task worktree. Keep the ordinary indexed verdict without reloading.
Blocker to landing: no named acceptance gain; measured processing-limit refusal. Assigned verdict-and-disposition step complete.
