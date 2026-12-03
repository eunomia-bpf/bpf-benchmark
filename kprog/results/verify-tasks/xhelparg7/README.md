# Unsigned output cap and native byte-loop representations

Run xhelparg7, 2026-12-03. Tracee named cohort: 9/13 accepted before, 9/13 accepted after, zero gains and zero losses. The final inline candidate generated thirteen B objects, retained eight identical-B verdicts, and loaded five changed B objects once each. All thirteen executable P comparisons are identical. programs.tsv and after-summaries.tsv record the individual results. Whole-application counts belong to the coordinator census.

The final candidate is 8f77a4e13c08844822fc90187e49200b0eb07c27. Its net production diff is +304/-11 in three files. Pass 2 recognizes the MOVZX/CMP/JB/MOV unsigned cap and derives byte-loop counts from native masks and nonzero branches. Pass 4 preserves byte accesses, fault choices, native register results and flags in a compact byte loop. The final range analysis treats entry values as unknown, uses only the nonzero implication of a low-word test, and works on a complete direct native CFG. Native P and the checker remain unchanged. No timing run occurred.

The post-LfbSoQ native window is retained in remaining-range-P.txt: P+0x32c3 loads u16, +0x32cb compares with 32000, +0x32d2 caps it, +0x32d7 adds 137, and +0x32dc zero-extends AX. Its maximum output length is 32137; event_data_map has 32536 bytes. The candidate represents the native cap as one unsigned minimum. Full-program acceptance remains pending.

| Request | Before | Final | Final refusing B | Processed | Native instruction or represented loop |
|---|---|---|---:|---:|---|
| post-GGEWu5 | refused | refused | 132963 | 16777217 | P+0x2c6b sub ebx,r8d after a component copy |
| post-LfbSoQ | refused | refused | 119460 | 16777217 | byte-copy representation at P+0x229d; load at +0x22a6 |
| post-O6Ccyo | refused | refused | 93521 | 16777217 | P+0xe2d test rcx,rcx; outer counter compares with 20 at +0xe20 |
| post-q5UtGl | refused | refused | 32795 | 16777217 | byte-copy representation at P+0xd6b; load at +0xd78 |

Each final refusal is the processing limit of 16777216. Bounded register windows, exact statistics and P mappings are in final-refusal-windows.txt, final-statistics.txt and final-P-origins.txt. The windows show independently variable byte-copy exits feeding subsequent native component iterations. Path multiplication across those exits and outer iterations is the next pass-4 issue to investigate. These observations establish no P-side defect.

Candidate rounds are retained in range/, loops/, loops2/, loops3/, loops4/, final/ and inline/. The subprogram variants produced the recorded object-section/relocation errors and zero-instruction Bad address results. The inline variant produced the final processing-limit results. Each round retains its own records. final/ was superseded while generation was running; its recorded process groups were stopped before the inline generation began.

The first round used verification-tool commit c6db3ef927932077af2c9cbe7b9507c483d222f9. The final loads used the subsequently landed 2bd8978136 update; inline/verify-commit.txt records its full hash. Its live diff adds a missing-inner-shape check. The recorded baseline real inner-map shapes were supplied. Before/after tool digests match for the final loads. The final guest used 3 GiB, two load workers and host CPUs 8-19.

No production change was landed because there was no acceptance gain. The seven candidate commits and patch series are saved under /workspaces/kprog-raw/worktrees-saved/kprog-xhelparg7-20261203T141833Z/. production-commits.txt lists every hash and subject; final-source.patch preserves the final diff. The task worktree was removed. Raw objects, metadata and logs remain under /workspaces/kprog-raw/xhelparg7/.
