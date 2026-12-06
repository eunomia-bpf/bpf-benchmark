xtetlimit129: completed both measured compiler steps; no landing.

Saved production commits:
2637cff9ab Restore measured fixed-frame scalar lowering candidate.
4e546a266b Recognize hexadecimal displacements in scalar address lowering.
04898b8e83 Preserve scalar tags after register conditional word moves.

Tetragon 0/14 -> 0/14 retained landed acceptances. BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0 named requests. Zero claims, loads or new checker verdicts.

Both representatives: 520 B / 63,218 slots at 7f5023a6ef -> 520 / 62,778 at 4e546a266b -> 520 / 59,384 at 04898b8e83. Each step differs under bsame for both requests. Recognition/exclusions pass; 1,200 LEA32 and 1,200 LEA64 native arithmetic cases pass; nine committed-source conditional-word tag-transfer cases pass.

Current mapping: frame object 64 -> colored cell 201 -> greedy spill 227; four stores, three reloads. The cell merges the min-derived word, shifted displacement plus 4, zero and recovered/read word. Store bb.9486 reaches bb.9493/9494; stores bb.9486/9518/14522/14531 reach bb.14532. Physical store bb.9518 loads cell 180 then adds 4. bb.14531 ends in the GPR32 identity assembly with an implicit full-register definition. Current local upper-word analysis loses live-in and assembly facts. The eligible before.mir coloring graph has a 496-byte clique bound and the same cost under 32 trial orderings; this is not a lower bound on the complete frame.

Exact next: restore the three saved commits. Prove upper-word/range facts across all reaching definitions of cell 201 and the displacement producer, retaining native 64-bit decrement wrap and scalar/map-value read recovery. Narrow that closed representation only when every store is proved; regenerate both, refresh identities, bsame, and claim/load changed B at most 512 B. A named gain triggers the other twelve and landing.

Blocker: 520-byte frame. No jobs remain. Worktree saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit129-20261206T212729Z. Raw outputs /workspaces/kprog-raw/xtetlimit129/; compiler intermediates removed. Receipt commit: ae1f9f3b24 Record Tetragon scalar type facts and remaining frame lifetimes.
