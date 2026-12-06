# xlsframe67 / xlsframe68: discriminator relation and immutable frame address

Named request: Tracee `post-LSEu4v`. Before: 0 accepted, 1 refused. After: 0 accepted, 1 refused. These are the named-request counts; application totals remain with the census.

Candidate commits, saved without landing:

- 783a0278a3 Lower private packed-tag writes directly to byte stores.
- e36aa7798e Recognize private local byte cells after lifetime coloring.
- 1640a98f5e Retain a full-width spill for a packed scalar discriminator.
- 751ca31276 Rematerialize immutable private frame addresses at reloads (88 production lines plus one freeze evidence row).

The retained predecessor MIR composition proves the W6 low-byte reload relation in `relation-proof.json`. Its B at 1640a98f5e was refused at B185779 / MIR bb.32339 / P0x1074 after 8,924 processed instructions. Entry frame: 488 B; helper: 16 B; rounded chain: 544 B. The P0xf55 shift from xlsframe66 was passed on the path to the later refusal.

The new production helper reconstructs an immutable address from a unique private spill store that dominates every reload. It handles immediate additions and register copies, and excludes volatile cells and unknown definitions. The x86 frame-allocation path calls it after its existing layout pass. Four focused checks passed: exact reconstruction, register clobber rejection, entry-path dominance, and volatile access retention.

Applying that helper to the retained MIR removed cell1268: arena address plus 264, with two reloads. Its B at 751ca31276 was refused at B185780 / MIR bb.32339 / P0x1074 after 8,924 processed instructions. Entry frame: 480 B; helper: 16 B; rounded chain: 512 B. Thus the requested eight frame bytes were recovered. Both verdicts remain recorded separately.

The remaining operation adds R7 to the arena pointer in R2. R7's nearest reaching definition is bb.32217, where two registers are added and then offset 138 is applied. The checker records a pointer type for this operand. `instruction-evidence.json`, `fixedframe/instruction-evidence.json`, and `r7-reaching-definitions.json` retain the instruction and source mapping. The source-level reason for this operand's type still needs analysis.

Each object differs under bsame from xlsframe43 and from its immediate predecessor. Each claim returned reserved, each changed B was loaded once, each index add exited zero, and subsequent lookup found its recorded refusal. `verify-commit.txt` pins 1640a98f5e for the first load and `fixedframe/verify-commit.txt` pins 751ca31276 for the second. Guest loads ran outside the generation memory limit. No timing runs were made.

The complete lifetime-component splitting, map-backed payload placement, private byte layout selection, and discriminator selection remain an experimental retained-MIR composition. This session did not produce a complete generation through gen.py. That integration remains required before these candidates can be evaluated as a production generation and landed. The immutable-address recovery itself is integrated in the saved production candidate.

Next: restore the four saved candidates in a fresh task worktree; trace R7 and its tag through bb.32217 to bb.32339/P0x1074; preserve the proven source scalar relation; integrate the dataflow layout into frame_allocation; generate the named request with gen.py, compare to both retained B and xlsframe43, and claim/load only a changed B. Land on a named-request gain.

Saved worktree: `/workspaces/kprog-raw/worktrees-saved/kprog-xlsframe67-20261206T063725Z`. Raw output: `/workspaces/kprog-raw/xlsframe67/`. Both composed MIR files are retained there as gzip products. The worktree was removed. No background jobs or pending claims remain.
