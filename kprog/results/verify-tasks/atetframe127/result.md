Production candidates saved; none landed:
08b5b86e41 Preserve proved arm64 context tags through scalar spills.
b4ac43dc1f Preserve proved arm64 arithmetic operand intervals.
063f28a066 Preserve physical register alias dependencies in spill analysis.
df699d0270 Preserve arm64 array lookup bounds across callee saves.
bbdd27ddde Order arm64 pointer-capable frame cells before scalar tags.

Recovered completed generation and one indexed 16 GiB Spark guest load from /workspaces/kprog-raw/atetframe124/; zero new generations or loads in this recovery. bsame.py: different from e2c3eb841f B. bbdd27ddde B: refused at B572/P0x74 after 1,064 processed, eight-byte scalar R7 spill to R10-536. Exact BTF statement match. 35 focused tests passed.

Landed counts: Tetragon post-BZEDvA 0/1 before, 0/1 after. BCC/Cilium/Katran/OTel/Tracee: zero named requests. Conditional fifteen unchanged and ungenerated.

Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe125-20261206T070023Z. No pending jobs.
Exact next step: restore saved chain, inspect B572/P0x74 scalar spill lifetime and reuse a dead frame cell or rematerialize with native arithmetic preserved; regenerate post-BZEDvA, compare against bbdd27ddde B, claim and load changed unindexed B once. Land on named gain, then conditional fifteen.
Blocker: recorded frame refusal; no infrastructure blocker. Receipt: kprog/results/verify-tasks/atetframe127/README.md.
