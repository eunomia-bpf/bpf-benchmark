# Context and helper-argument translation

The fourteen requests in final-requests.tsv were refused in the 20261203T1140Z x86 census. The preceding context steps accepted seven of them. The conditional-load and masked-word steps accepted four additional Tracee requests. The compared-low-word step accepted post-oQtfDS. Its final accepted count is BCC 1/1 and Tracee 11/13 (12/14); the census subset was BCC 0/1 and Tracee 0/13. Full application counts remain in the coordinator census.

| Request | Before this step | After | Retained decision |
|---|---|---|---|
| post-hA2pHC | refused | accepted | verdicts, 898043 processed |
| post-sx7JR4 | refused | accepted | verdicts, 149895 processed |
| post-71y6fh | refused | accepted | helper-verdicts, 1306802 processed |
| post-l8qdMM | refused | accepted | mask-verdicts, 67702 processed |
| post-3EJcuD | refused | refused | helper-verdicts, B25462, 16777217 processed |
| post-dn41Tr | refused | refused | helper-verdicts, 16777217 processed |
| post-oQtfDS | refused | accepted | word-verdicts, 314000 processed |
| post-AgV8jz | accepted | accepted | unchanged B |
| post-9f2nfr | accepted | accepted | unchanged B |
| post-OiT9nK | accepted | accepted | unchanged B |
| post-Vbr8q6 | accepted | accepted | unchanged B |
| post-WzkiRt | accepted | accepted | unchanged B |
| post-j33r6k | accepted | accepted | unchanged B |
| post-zfqTcT | accepted | accepted | unchanged B |

Production commits: d5045d1fac preserves context loads on their conditional incoming edges (65 additions, 4 deletions); 5033d260a3 carries masked-word equality facts to later register copies (61 additions). 30c7d70d36 preserves compared low words across repeated scalar materializations (90 additions). These changes follow design.md's faithful interpreter specialization and ordinary stock-verifier analysis. Conditional-load/mask generation and launcher commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. The word load used that worktree launcher and the shared guest loader at 2bd897813666ac8b475ef08c9d874681cc8c03e8 (committed 14:04:09Z, load completed 14:09:43Z); its explicit INNER shapes were retained. Raw outputs and generation provenance: /workspaces/kprog-raw/xctx8/.

The final-equivalence, final2-equivalence and mask-equivalence tables retain executable/BTF/map comparisons. Equal B kept its existing verdict. This receipt reads retained evidence and performs zero loads.

The helper-gen variant of post-3EJcuD reached 16777217 processed instructions. The final variant matches that retained refused B. For post-dn41Tr, the instruction-limit neighborhood maps to P's byte-copy loop at 0x2b28-0x2b31. These are recorded as instruction-limit decisions, with the native and generated instructions in limit-instruction-evidence.txt.

The low-word candidate was generated at 1921f19278 with word-candidate.patch and landed as 30c7d70d36. word-equivalence.tsv compares all fourteen B: only post-oQtfDS differs. It was loaded once and accepted (314000 processed, stack 464). Thirteen unchanged B retain their decisions, including all eleven previously accepted requests.

The low-word rewrite matches exact scalar diamonds and only replaces dominated truncations or masks observing at most 32 bits. The original upper-word consumers and branches remain. P+0xf34 copies ESI into EDX, and P+0xf36/P+0xf39 bound this low word by 110 before later bit-mask consumers. The earlier refusing helper B88869 is P+0x1961, with RBX moved into RDI at P+0x195e. The successful B retains P's instructions and the same helper call site.

Continuation completed in xctx9. Production 30c7d70d36 and 143f9a578f are landed. The final freeze-gen B is equal for all fourteen requests. See ../xctx9/result.md for the two retained native-loop instruction-limit decisions and the exact next step. Both task worktrees are removed.
