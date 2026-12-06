# xtetlimit64: branch joins and retained Boolean combinations

Tetragon's 14 named requests remain accepted 0/14 before and 0/14 after, refused 14/14. Retained B at 3c17c36b197203ab2901e8c2cf3b1bc2caaa93e7 is refused: processed 16,777,217; first refusal B30518/P0x1f31. Its frame is 504 bytes, rounded to 512. The ordinary load used verification commit e23312a465d151ebdc0558343476c13021930a47. This task analyzed the retained xtetlimit61 capture and made zero loads or captures.

The native CFG prefix from P0x1d34 has five paths when stopped at the loop exit P0x2137, the bit-0 branch region P0x1d5e, or the identifier load P0x1f31. One ends at the loop exit, two at P0x1d5e, and two at P0x1f31. Both joins combine a path that loads r12d at P0x1f23 with a path that sets r12d=0 at P0x1d51. These are different source values. The prefix stops before helper chains; it does not enumerate complete dynamic paths.

The retained buffer contains 450,553 instruction visits. Full-state records show the following identity-normalized shapes. Identities are removed only for counting printed shapes; that operation establishes neither semantic equivalence nor checker state equality.

| B anchor | Instruction visits | Full-state records | Full shapes | Packed-tag shapes | Cache-pair shapes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29998 | 344 | 172 | 172 | 1 | 54 |
| 30037 | 173 | 173 | 173 | 1 | 54 |
| 30468 | 346 | 173 | 173 | 1 | 54 |
| 30494 | 345 | 345 | 345 | 1 | 54 |

At every anchor, grouping records by loop index R8=0,4,8,12 gives 2,6,18,54 different fp-96/fp-104 cache pairs. At index 8 the pairs cover all 9*2 observed component shapes; at index 12 they cover all 9*6. The local cardinality multiplies by three per additional result. The earlier lifetime analysis identifies these two words with the four res u32 lanes and proves their Boolean bounds. These counts measure retained source-result alternatives; they do not identify the dominant cause of all 16,777,217 processed instructions.

The three packed stack-tag words remain 0x690069996969660, 0x9999600099100c60 and 2457 in every full-state record at all four anchors. The incoming r12 spill at B30037 has fp-344=mmmm0 in 168 records and mmmm6 in five, accompanied by fp-416=0 or map_ptr respectively. P0x1f23 overwrites r12d. At B30468 all 173 records have fp-344=mmmm0; B30494 has the same tag in all 345 records. Thus this incoming tag alternative is already removed after the load. At B30494 the value spill distinguishes zero (173 records) from a full-u32 scalar (172), matching the source zero versus loaded value.

Observed consecutive instruction edges are recorded separately from discontinuities in the partial capture. B29984->29985 appears 172 times; B30467->30468 appears 173 times. B30471->30481 appears 343 times, and B30481->30482 appears 343 times. The cache-read tag dispatch at B30511->30512 and B30513->30514 appears 345 times each. No other static successor of those last four branches is observed contiguously. Frequencies of full-state records and instruction visits are kept separate.

Seven production-source files restored from xtetlimit63 match xtetlimit59 hashes. The measured joins provide no new source-equivalent metadata rewrite. The saved worktree was removed, with zero new production delta. No generation, bsame comparison, ordinary load, capture or verdict-index update was performed; no background job remains. Raw evidence remains under /workspaces/kprog-raw/xtetlimit64/.

Next step: On the retained native CFG and source lifetimes, prove an accumulator reduction for res[4]: the only reads before overwrite are P0x2137/P0x213b/P0x213f/P0x2143, combined by AND at P0x214c/P0x214e/P0x2150 for ty==6 or OR at P0x2154/P0x2156/P0x2158 otherwise, then zero-tested at P0x215a. Account for loop exit length and initialization, and retain every observable effect. If the proof supports it, implement the reduction in lowering with native P unchanged, rather than replacing distinct Boolean values or changing checker limits. Keep the rounded frame <=512 B. Generate only the still-refused representative post-13aOPX with the worktree generator, compare with bsame.py, and claim/add one first load of a different unrecorded B. The existing capture needs no second capture or ordinary load.
