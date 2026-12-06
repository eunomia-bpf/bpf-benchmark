# xlsframe69: exact private-tag reload relation

Named request: Tracee `post-LSEu4v`. Before: 0 accepted, 1 refused. After: 0 accepted, 1 refused. Application totals remain with the census.

Restored candidate `c8b3bf90fa1ac774f4e4f0a6743b549c3c0357f1` contains 209 production lines and three freeze evidence rows from 783a0278a3, e36aa7798e, 1640a98f5e, and 751ca31276. It was saved without landing at `/workspaces/kprog-raw/worktrees-saved/kprog-xlsframe69-20261206T065027Z`. The task worktree was removed.

The retained B at 751ca31276 was refused at B185780 / P0x1074 after 8,924 processed instructions, with entry frame 480 B, helper 16 B, and rounded chain 512 B. Its verdict remains recorded.

The source of the lost relation is the bb.32216 reload of private map offset 200 into W8. The predecessor predicates use private discriminator spill 2311, while this reload creates a separate abstract scalar identity. W8 becomes the discriminator stored in private spill 2313 at bb.32221, subsequently tested at bb.32338 before the R7 operation at P0x1074.

The diagnostic traces 14,623 predecessor blocks and finds 18 paired last definitions, with no unmatched reaching definition. Every selected map write and matching private spill write stores the same unchanged register. An exhaustive scan finds 24 map-offset-200 stores, all paired with spill 2311, and 33 loads; all private scalar-map roots have the canonical direct-access form. The diagnostic replaces only bb.32216's map load with a full-width read of spill 2311 followed by ALU32 AND -1. This preserves the exact low 32 bits of the original map load, including its upper tag bits. `emitted-reload.json` confirms the ALU32 operation in emitted B. Four restored immutable-address checks passed.

The new retained-MIR diagnostic B passed P0x1074 and was refused at B186227 / MIR bb.33574 / P0x10cf after 9,139 processed instructions. Entry frame: 480 B; helper: 16 B; rounded chain: 512 B. R7's nearest reaching definition is bb.33452. Its predecessor bb.33451 repeats the map-offset-200 reload into W9, while the earlier predicates use private spill 2311. `instruction-evidence.json` and `next-r7-definitions.json` retain the exact instruction mapping and state evidence.

The diagnostic B differs under bsame from both xlsframe68's fixed-frame B and xlsframe43. Claim exited 1 (reserved), the changed B was loaded once, index add exited zero, and lookup retained the refusal. Verification sources are pinned to c8b3bf90fa1ac774f4e4f0a6743b549c3c0357f1. The generation memory limit covered the MIR compilation only; the guest load ran outside it.

This B is a retained-MIR diagnostic composition, with provenance in `source-provenance.json`. Full generation through gen.py and production integration of lifetime splitting, map-backed payloads, private byte selection, and discriminator selection remain pending. `integration-points.json` enumerates the application-indexed choices in the predecessor composition that still need dataflow selection. No production change was landed.

Next: restore c8b3bf90fa in a fresh task worktree; generalize the paired-store exact-low32 reload analysis, including the repeated bb.33451 relation; replace the predecessor layout's numeric block/cell choices with dataflow selections in frame_allocation; run this request through gen.py; compare with the most recent retained B and xlsframe43; claim and load only a changed B once. Land on a named-request gain.

Raw evidence and the compressed composed MIR remain in `/workspaces/kprog-raw/xlsframe69/`. The used scratch MIR was removed. No background jobs or pending claims remain. No timing runs were made.
