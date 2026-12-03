# Context argument continuation

post-oQtfDS now passes the stock checker. Its single changed-B load processed 314000 instructions with stack depth 464. The fourteen-request subset changed from 11 accepted to 12 accepted, with zero accepted-to-refused transitions.

| Application | This session before | After |
|---|---:|---:|
| BCC | 1/1 | 1/1 |
| Tracee | 10/13 | 11/13 |

The original 20261203T1140Z census refused all fourteen; preceding steps and this continuation have accepted twelve. Application-wide counts come from the coordinator census.

Production: 30c7d70d36 preserves the compared low word across exact scalar materializations (90 additions). 143f9a578f retains independent freeze choices in that matcher (9 additions, 6 deletions). Both follow design.md's faithful interpreter specialization submitted to the stock verifier's ordinary analysis. Previous d5045d1fac and 5033d260a3 results are recovered in the xctx8 receipt.

The first word generation changed only post-oQtfDS; thirteen equal objects retained their decisions. Final freeze-gen regenerated all fourteen; every executable/BTF/map comparison is equal to word-gen. Zero loads followed that equality result. The focused IR check keeps distinct freezes independent and still projects the same scalar SSA value.

The word load used the worktree launcher at c6db3ef927 and shared guest loader at 2bd8978136. All later candidate loads used kprog/verify at 2bd8978136. Verification hashes are recorded. Raw runs, every generated B, first-attempt records, logs and scripts remain under /workspaces/kprog-raw/xctx8/.

## Remaining native byte-copy loops

post-3EJcuD remains refused at B25462, the branch for P+0x2f65. P+0x2f09 masks length with 4095; its zero exit precedes the length-minus-one bound at P+0x2f47. The native loop at 0x2f4e-0x2f65 reads and stores one byte, increments the index and exits on a zero byte or the bound.

post-dn41Tr remains refused at B175698, the index reload preparing P+0x2b36's byte store (nearest generated BTF line 10179). P+0x2af1 masks length with 4095; P+0x2b09 exits on zero, and P+0x2b21 computes length minus one. The byte-copy loop is 0x2b28-0x2b40.

Both retained loads reached 16777217 processed instructions. The register states already carry the 4094 maximum iteration index. These are processed-instruction-limit decisions while analyzing native bounded loops; they establish no unsafe P access. P and the checker remain unchanged.

A pass-4 bound-only candidate generated two different B and loaded each once; both reached the instruction limit. A function representation generated two further different B: post-3EJcuD was refused before instruction analysis with Bad address (processed 0); post-dn41Tr again reached the instruction limit. The entry/relocation-guard refinement changed only post-3EJcuD and was loaded once with the same pre-analysis result. All five failed candidate decisions are retained. These loop changes have no accepted gain and remain only as the saved loop-final-candidate.patch.

Six changed B were loaded once each during this continuation: the accepted word variant and five refused loop variants. The final compiler has only the word fix and the freeze distinction.
