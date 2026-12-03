# Context and helper-argument translation

The fourteen requests in final-requests.tsv were refused in the 20261203T1140Z x86 census. The preceding context steps accepted seven of them. This step accepted four additional Tracee requests. Its final accepted count is BCC 1/1 and Tracee 10/13 (11/14); the census subset was BCC 0/1 and Tracee 0/13. Full application counts remain in the coordinator census.

| Request | Before this step | After | Retained decision |
|---|---|---|---|
| post-hA2pHC | refused | accepted | verdicts, 898043 processed |
| post-sx7JR4 | refused | accepted | verdicts, 149895 processed |
| post-71y6fh | refused | accepted | helper-verdicts, 1306802 processed |
| post-l8qdMM | refused | accepted | mask-verdicts, 67702 processed |
| post-3EJcuD | accepted | accepted | final2-gen and mask-gen equal retained B |
| post-dn41Tr | refused | refused | helper-verdicts, 16777217 processed |
| post-oQtfDS | refused | refused | helper-verdicts, B88869, scalar expected ctx |
| post-AgV8jz | accepted | accepted | unchanged B |
| post-9f2nfr | accepted | accepted | unchanged B |
| post-OiT9nK | accepted | accepted | unchanged B |
| post-Vbr8q6 | accepted | accepted | unchanged B |
| post-WzkiRt | accepted | accepted | unchanged B |
| post-j33r6k | accepted | accepted | unchanged B |
| post-zfqTcT | accepted | accepted | unchanged B |

Production commits: d5045d1fac preserves context loads on their conditional incoming edges (65 additions, 4 deletions); 5033d260a3 carries masked-word equality facts to later register copies (61 additions). Both follow design.md's faithful interpreter specialization and ordinary stock-verifier analysis. Verification tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. Raw outputs and generation provenance: /workspaces/kprog-raw/xctx8/.

The final-equivalence, final2-equivalence and mask-equivalence tables retain executable/BTF/map comparisons. Equal B kept its existing verdict. This receipt reads retained evidence and performs zero loads.

The intermediate helper-gen variant of post-3EJcuD reached 16777217 processed instructions. The final variant matches its retained accepted B. For post-dn41Tr, the instruction-limit neighborhood maps to P's byte-copy loop at 0x2b28-0x2b31. These are recorded as instruction-limit decisions, with the native and generated instructions in limit-instruction-evidence.txt.

Next: continue post-oQtfDS from the existing worktree /var/tmp/kprog-worktrees/kprog-xctx8, kprog/x86/packet_bounds_ir.cpp and /workspaces/kprog-raw/xctx8/word-gen. Its bpf_get_stackid call B88869 maps to P+0x1961; the native ctx is moved from RBX into RDI at P+0x195e. The new low-word candidate has generated all fourteen B and changes only post-oQtfDS.
