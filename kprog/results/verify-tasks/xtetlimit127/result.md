xtetlimit127: measured read-lifetime step completed; no landing.

Saved candidate commits:
45bb78d054 Retain measured fixed-frame candidate for lifetime reduction.
ab1d954111 Retain Boolean lowering dependency for measured frame.
e8870bbebe Keep proven external indexed word reads in narrow scalar storage.

Counts: Tetragon 0/14 -> 0/14 landed acceptances. BCC, Cilium, Katran, OTel and Tracee: 0/0 -> 0/0 named requests; global counts unchanged. Zero claims and zero loads.

Both post-13aOPX and post-1O5BCt: 520 B / 66,627 slots -> 520 B / 63,218 slots, both different under bsame against xtetlimit125. The source-proved scalar/map indexed MOV32 path retains physical read/recovery behavior and drops inapplicable stack metadata. Recognition exclusions passed; ordinary-handler comparison passed 300 cases.

New post-13aOPX fp-520 references: B25025 store/P0x1658, B28837 reload/P0x169e, B28976 store/unmapped, B31775 reload/P0x216d; four references versus 44 before. The new allocation's spill identity needs fresh MIR mapping.

Exact next: restore the three candidate commits in a fresh task worktree. Retain backend intermediates for one representative, bsame against this B, map the new four-access fp-520 cell and all reaching definitions, then shorten the two measured lifetimes from proved live values. Regenerate both after an actual change. Load only changed objects at most 512 bytes under vindex claim; a named gain triggers the remaining twelve and landing.

Blocker: 520-byte frame. No jobs remain. Worktree saved/dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit127-20261206T200020Z/. Raw: /workspaces/kprog-raw/xtetlimit127/. Receipt: kprog/results/verify-tasks/xtetlimit127/README.md. Compiler intermediates removed; raw data retained.
