# Tracee fused field comparison candidate verdict

The agenerr76 pipeline completed with exit 0 at 2026-12-06T00:51:51Z. Request post-xKDiTz B generated at candidate c7baba6639432c74eb789ecbb550ecc8ee6651bc differs from its retained predecessor under bsame.py. Its first-load claim returned reserved (exit 1), and the pipeline performed one ordinary checker load on Spark1 and durably indexed the refusal under key `e04e444aa20cb247950ede8fe1e55deede02944344979e3296d60ca0db3cc9ae`. Source and verification commit are both c7baba6639432c74eb789ecbb550ecc8ee6651bc. The records and returned identity retain the context and object hashes.

| B source commit | Verdict | Processed instructions | Frame bytes | First refusal |
| --- | --- | ---: | ---: | --- |
| 20573b5c32 | Refused, retained from agenerr73 | 16,777,217 | 272 | B22947 / P+0x4084 |
| c7baba6639 | Refused, agenerr76 first load | 16,777,217 | 288 | B20548 / P+0x3780 |

The candidate checker message is `BPF program is too large. Processed 16777217 insn`. B20548 is `r1 += -8`, mapped by BTF to generated line 44585. That line invokes `ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X14, ARM64_X13, ..., 8ULL)`. Its nearest P marker is P+0x3780 `ldr x14, [x13, #8]`, confirmed in the retained native proof object. All seven neighboring candidate BTF source lines match the reconstructed generated source. The receipt preserves the BTF rows, instruction bytes, source marker and native context. This instruction identifies where processing stopped; the ordinary log does not establish the distribution of state visits.

The predecessor pipeline saved the candidate and removed its worktree at 00:51:51Z. Its saved directory is `/workspaces/kprog-raw/worktrees-saved/kprog-agenerr76-20261206T005151Z`. Candidate c7baba6639 is outside the recorded origin/master ancestry and did not land. The predecessor's compiled differential check records 69,632 passing cases; this session did not repeat it.

| Application and scope | Accepted before | Accepted after | Total |
| --- | ---: | ---: | ---: |
| Tracee named cohort: post-BYpc61, post-JKA8lH, post-xKDiTz | 2 | 2 | 3 |

post-BYpc61 and post-JKA8lH retain their acceptances with zero generation and zero loads. Full application totals remain with the census. This session performed zero B generations, ordinary loads or diagnostic captures and made no production commit. It restored the candidate's five changed paths in the agenerr77 task worktree solely to reconstruct source for mapping, then saved and removed that worktree. `mapping-worktree-drop.log` records the outcome. The compressed first-load log and returned JSON are included; original raw evidence remains under `/workspaces/kprog-raw/agenerr76/`.

Exact next step: Run the single permitted rotating state diagnostic for retained post-xKDiTz B at c7baba6639. Histogram B20535-B20558 / P+0x3780 and the most visited instructions, retain direct and expansion source mappings, and select a semantics-preserving lowering change from the measured state distribution. Reuse the indexed refusal without regenerating B or repeating its ordinary load.

The processing limit remains the outstanding cause of refusal. The predecessor pipeline and transfer server have ended; this receipt has no running background dependency. Raw receipt evidence is `/workspaces/kprog-raw/agenerr77/`.
