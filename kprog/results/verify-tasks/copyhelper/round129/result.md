copyhelper129 — cursor interval dependencies

Completed the measured-cause step. Restored the five saved candidates on e9ffe03ad1 in the task worktree, checked the existing residual proofs, and traced the retained diagnostic without generating or loading another B. No new production transformation landed.

Source and verification identity: retained B at 74134bdd449cba86c6efd66358e49c30e7ea74ba; post-fg2gAp ordinary verdict refused at B125895 / P0x4778 after 16,777,217 processed instructions, stack 512 bytes. post-vGBOlO keeps its identical retained indexed refusal. These verdicts remain with that B.

Measured definitions:
- The capture visits B122746/B122747/B122748 106 times each. It has zero instruction visits at the alternative stores B122738/B122777; their mappings are static evidence only.
- B122746 loads fp-400 into R1 with 27 distinct normalized base intervals. At B122747, R3 has one interval, 0..4094, in all 106 additions. B122748 stores 27 resulting intervals to fp-432.
- For every one of the 27 additions classes, the result lower endpoint equals the base lower endpoint, and its upper endpoint equals the base upper endpoint plus 4094. All 27 result intervals equal the 27 fp-432 interval classes measured at the residual stopping point. This traces every class through the observed definition; it does not identify how much each class contributes to the full ordinary processing count.
- Representative input base: 2304..14577; previous-length input: 0..4094; result: 2304..18671. Thus the distinctions already exist before this addition rather than being introduced by a split in its length input.
- Static instruction decoding shows B122710/B122711 copy fp-456 into fp-400. The tag-dependent alternative B122713..B122716 also uses fp-456, with an additional base. The preceding stores to fp-456 are B110094/B110104/B110131, mapped to the earlier native RDI += R14.

Native dependencies, using coordinates from the retained trusted_x86.proof.o:
- P0x4725 reads the preceding copy length from [RSP]. P0x4729 computes RDI = preceding_length + old_R14, modulo 2^64. P0x472c copies that raw cursor into R14. P0x472f/P0x4735 form the destination ((raw_cursor & 16383) + R15), modulo 2^64.
- The current residual count is a different value at [RSP+0x20]. P0x46cf..P0x471f select and bound it using the helper-derived length and [RSP+0x28] budget, with the existing zero-budget path. P0x4778 tests its low bit.
- P0x4644 adds the preceding length to R13. P0x4648/P0x464e distinguish zero budget; P0x4650 subtracts RBP only on the nonzero path, and P0x4655/P0x4657 handle budget exhaustion. An unconditional cursor-plus-budget conservation claim does not cover the zero sentinel.
- The earlier addition storing fp-456 is P0x455f. Coordinates in native-dependencies.json came from the pre-link request.native.o and are recorded separately; proof-native-dependencies.json is the coordinate reference for the retained B and this receipt.

Proof boundary:
count_disjoint records that private count memory survives the decoded stores; x86_residual_copy_indices propagates the count's low bits and index offsets over the reaching residual paths. It reconstructs the qword prefix and residual indices. Neither analysis establishes an equality between the accumulated cursor and that count. Matching endpoints differing by 24 in the capture also do not prove equality of the concrete native registers. The raw cursor expression above is exact locally, but no count-only replacement or cross-stage cursor/budget relation was proved. No such replacement was emitted.

Validation: the restored tests pass 20,480 residual overlap/index cases, 6,144 move identities and their alias/entry/update counterexamples. relation_unit.py checks 150 positive-budget arithmetic cases, the zero-sentinel counterexample and two region inputs with equal current count but different raw/masked cursor values. These local inputs show the existing count/disjointness facts alone are insufficient; they are not a claim of full-program reachability. interval-checks.json verifies all 27 interval matches. Zero new generations, bsame comparisons, claims, ordinary loads or diagnostic loads: there is no new B.

Counts before -> after: named x86 Tetragon 0/2 -> 0/2; copy/fill cohort 33/43 -> 33/43; x86 Tracee 7/8 -> 7/8.

The restored candidate commits are f2ba3d6451, 71bf4f2bd6, 0d0a718f5d, dd19cff5bc and 6e6654c334. Saved and dropped to /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper129-20261206T083708Z. No task worktree, generation intermediate or background job remains. Raw analysis and logs stay under /workspaces/kprog-raw/copyhelper129/.

Exact next step: restore those five candidates, trace the incoming cursor through B110094/B110104/B110131 at P0x455f and its preceding native copy/budget updates, and prove a cross-stage cursor/budget invariant on every reaching path, including the zero sentinel and budget-exhaustion exits. Decide whether that proved relation can reconstruct both the live R13 value and raw R14 cursor without carrying the 27 upstream interval classes. The current blocker is that cross-stage invariant, not the residual low-bit index identity. Only after a source-equivalent lowering is established, preserve decoded reads, ordered stores, register values and flags, keep combined frames <=512 bytes, generate these two requests, compare retained B with bsame.py, claim each changed B, load each reserved B once and land on a named-request gain.
