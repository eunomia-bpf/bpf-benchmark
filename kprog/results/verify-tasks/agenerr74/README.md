# Tracee constant-endpoint candidate verdict

The agenerr73 pipeline completed with exit 0. post-xKDiTz B generated at candidate 20573b5c321077f627b83b5e95b09da357fa9184 was different from its retained predecessor, reserved its first load with claim exit 1, and received one ordinary checker load on Spark. The durable index records refusal under key `120a53f391015f1c9ac9f72a8610742f4ee4ff293b8872c4c167a827e776d721`. Both source and verification commit are 20573b5c321077f627b83b5e95b09da357fa9184. The identity and records files retain the load context and object hashes.

| B source commit | Verdict | Processed instructions | Frame bytes | First refusal |
| --- | --- | ---: | ---: | --- |
| c5da14efe2 | Refused, retained from agenerr71 | 16,777,217 | 288 | B19124 / P+0x3128 |
| 20573b5c32 | Refused, agenerr73 first load | 16,777,217 | 272 | B22947 / P+0x4084 |

The candidate checker message is `BPF program is too large. Processed 16777217 insn`. B22947 is `*(u32 *)(r10 -72) = r2`, in compare-flag lowering at generated line 52111. Its BTF source line invokes `ARM64_SIM_L_SET_SUB_FLAGS` for X12 and X8. All six neighboring candidate BTF source lines match the retained reconstructed generated source. The nearest P marker and native proof disassembly map this site to P+0x4084 `cmp x12, x8`, followed by P+0x4088 `b.eq 0x40a8`. `instruction-evidence.json` and `native-context.txt` preserve these mappings. The instruction marks where processing stopped; the existing log does not establish which site contributes the most states.

The pipeline saved the candidate patch and removed its worktree at 00:31:02Z. The saved directory is `/workspaces/kprog-raw/worktrees-saved/kprog-agenerr73-20261206T003102Z`. Candidate 20573b5c32 is outside the recorded origin/master ancestry and did not land. The earlier compiled differential check remains recorded as 69,632 passing cases in `check.json`.

| Application and scope | Accepted before | Accepted after | Total |
| --- | ---: | ---: | ---: |
| Tracee named cohort: post-BYpc61, post-JKA8lH, post-xKDiTz | 2 | 2 | 3 |

post-BYpc61 and post-JKA8lH retain their acceptances. This session performed zero generations, ordinary loads or diagnostic captures and made no production change. Full application totals remain with the census. The compressed first-load log and returned JSON are included; original data remain under `/workspaces/kprog-raw/agenerr73/`.

Exact next step: run the single permitted rotating state diagnostic for retained B at 20573b5c32, histogram states around B22943–B22949 / P+0x4084, then select a semantics-preserving lowering site from the measured state distribution. Reuse this indexed refusal without regenerating B or repeating its ordinary load. The processing limit remains the outstanding cause of refusal. The predecessor generation and verification jobs have ended; no background dependency remains for this receipt.
