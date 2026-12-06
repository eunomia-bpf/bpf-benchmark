Saved candidate commits (unlanded):
cfa7443b151e28c0193ffd7118580adb296158fb Fold a guarded Boolean result lifetime during native specialization (production +1152/-39; records +74/-0).
4cd8a1f7f9e3c9e0d51ab63a531d6de449cd423b Include local call entries in Boolean fold CFG guards (production +8/-0; records +0/-0).
9f281725ed4d788d9f91111df85e119b5f07f856 Apply the closed result fold in programs with native subfunctions (production +4/-2; records +26/-0).
92a1d21114fa7466505eabf2870d1410b2bfa2c1 Exercise Boolean provenance and alternate fold entries (production +0/-0; records +6/-0).
Tetragon: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
B at cfa7443b15: bsame same as retained 3c17c36b19; zero loads.
B at 9f281725ed: bsame different; frame 504 B rounded 512 B; claim reserved; one load; refused, processed 16,777,217; first refusal B37237/P0x2359; indexed add durable.
Verification source: 441efdcd3d27cd9c87ea81771b15ebf809547b0d.
Checks: 13 negative matcher cases; 2741 instruction blocks unchanged; original publication retained.
Worktree saved and removed: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit66-20261206T050215Z
No background jobs or PIDs remain. Blocker: the named B still reaches the processing limit.
Exact next step: Restore the saved xtetlimit66 candidate stack in a fresh task worktree. Inspect the remaining reduction lifetime ending at P0x234d/P0x2351/P0x2355/P0x2359. Use the one available diagnostic capture of B at 9f281725ed to count state alternatives around B37223-B37237, then implement only a source-equivalent change supported by that evidence. Keep the indexed ordinary refusal; do not repeat its ordinary load.
