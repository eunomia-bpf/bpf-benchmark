xtetlimit127: narrow external word-read lifetimes; frame remains 520 bytes.

Tetragon named cohort: 0/14 -> 0/14 retained landed acceptances. BCC, Cilium, Katran, OTel and Tracee each have 0/0 -> 0/0 in this cohort; their totals remain with the coordinator census. Zero claims, zero checker loads, zero new checker verdicts. No timing, image or kernel build ran.

Saved candidate commits, not landed:
45bb78d054 Retain measured fixed-frame candidate for lifetime reduction.
ab1d954111 Retain Boolean lowering dependency for measured frame.
e8870bbebe Keep proven external indexed word reads in narrow scalar storage.

The first two commits retain the complete candidate through 7d9ca41471 on master 939a68eb32. The production change selects indexed MOV32 only when every source context permits scalar/map-value bases and scalar indices. Recovery, effective-address calculation and both physical read routes remain. The read result stays a word until the architectural zero-extension write. The source proof excludes stack/context metadata routes; the common handler handles all remaining cases. freeze-open.tsv records the source evidence. This follows the design's faithful interpretation and ordinary pointer-operation checking before acceptance.

Recognition selected 15 sites including P0x216d. Missing context, an excluded tag in any context, a pointer index, changed destination width and relocations were rejected. The extracted ordinary MOV handler and the emitted narrow path agree in 300 host cases covering scalar/map tags, recovery, destination aliases, boundary words and high-word clearing. These exercise the handler with a shared memory-read primitive; they are not guest verdicts. The test source, source handler and output are retained.

Generation at e8870bbebe completed with exit 0 using task-worktree kprog/verify/gen.py, CPUs 12-19, one worker and a generation-only 6 GiB limit. Both post-13aOPX and post-1O5BCt measure 520-byte frames and 63,218 instruction slots, versus 520 bytes and 66,627 slots at 48d870f091 (3,409 fewer slots). Both are different from their xtetlimit125 objects under bsame.py. The frame precheck stops both before a claim or load. Their prior ordinary verdicts remain attached to their prior objects.

For post-13aOPX, fp-520 has four references, versus 44 in the predecessor. B25025 stores at P0x1658; B28837 reloads at P0x169e. B28976 stores without a native source label; B31775 reloads at P0x216d. Fp-512 has two references at each of P0x1f5b and P0x1d73. Exact opcodes, register fields, mapped source lines and locations are in instruction-evidence.json. Backend allocation changes after lowering; this new fp-520 cell is not identified as the former greedy-247 cell without a new MIR mapping.

The measured read-lifetime step is complete without a named acceptance gain. The worktree was saved and dropped at /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit127-20261206T200020Z/. All raw objects and logs remain under /workspaces/kprog-raw/xtetlimit127/. Task compiler intermediates were removed after extraction. No background jobs remain.

Exact next step: restore commits 45bb78d054, ab1d954111 and e8870bbebe in a fresh task worktree on current master. Retain one representative's backend intermediates for a diagnostic generation and compare it to this retained B before any load. Map the new four-access fp-520 cell to its current greedy spill and all reaching definitions, especially the P0x1658 -> P0x169e value and B28976 -> P0x216d value. Shorten or reconstruct those specific lifetimes from proved live values, preserving scalar/map cases; do not reuse the old spill-247 identity. Regenerate both representatives only after the next actual lowering change. A changed B at most 512 bytes follows the shared claim protocol for one ordinary load; a named gain triggers the other twelve and landing. Blocker: the frame is still 520 bytes.
