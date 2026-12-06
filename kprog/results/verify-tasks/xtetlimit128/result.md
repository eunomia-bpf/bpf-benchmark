xtetlimit128: measured scalar LEA32 step completed; no landing.

Saved candidate commits:
ee3a18ebc8 Retain measured fixed-frame candidate for lifetime reduction.
7f5023a6ef Keep proven scalar LEA word destinations in narrow storage.

Counts: Tetragon 0/14 -> 0/14 retained landed acceptances. BCC, Cilium, Katran, OTel and Tracee: each 0/0 -> 0/0 named requests; global totals remain with the coordinator census. Zero claims, zero loads, zero new checker verdicts.

Both post-13aOPX and post-1O5BCt: 520 B / 63,218 slots -> 520 B / 63,218 slots; both different under bsame against e8870bbebe, each with ten changed executable slots. The four fp-520 accesses remain at B25025, B28837, B28976 and B31775. Scalar LEA32 recognition and exclusions pass; native arithmetic comparison passes 1,200 boundary cases. The new path is selected at eleven word sites, including P0x169e and P0x2175; map-value operands retain the ordinary handler.

Fresh baseline mapping: frame object 64 -> colored slot 203 -> greedy spill 235. Store bb.10547 reaches reload bb.10571 (IR 29240); stores bb.10547 and bb.10584 reach reload bb.15583 (IR 43075). The first stored value is scalar CMOV32 result %50650. The second is %50651, loaded from greedy slot 246 then increased by 4. Slot 246 stores %51004, which copies %50649 then shifts left 2; %50649 is the first reload minus 1, the alternate constant 3, or its subsequent word identity. LEA32 lowering leaves these measured spill lifetimes present.

Exact next: restore ee3a18ebc8 and 7f5023a6ef in a fresh task worktree. Use backend-frame-evidence.json, value-lifetime-evidence.json and second-root-definitions.json to keep the min-derived value and its shifted displacement in a proven narrow representation across their reaching definitions and consumers, preserving scalar/map-value read recovery. The scalar LEA32 extension alone does not remove this cell. Retain intermediates for fresh mapping after an actual change, regenerate both, compare with these retained objects, and claim/load only a changed B at most 512 bytes. A named gain triggers the other twelve and landing.

Blocker: 520-byte frame. No jobs remain. Worktree saved/dropped: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit128-20261206T210819Z. Raw outputs: /workspaces/kprog-raw/xtetlimit128/. Compiler intermediates removed; all raw objects, evidence and logs retained.
