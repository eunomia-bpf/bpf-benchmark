# Tracee pending-result collection

Snapshot: 2026-12-03T05:59:15.511609+00:00. Run aptradd9; generator e32478ccfc636407a288294ed0fb049185f32852. Production changes: zero.

| Application and scope | Before | Collected checkpoint |
|---|---|---|
| Tracee, inherited 44-request cohort | 0 accepted / 35 refused / 9 generation errors | 0 accepted / 38 refused / 6 generation errors |

Counts retain inherited outcomes for pending requests. Whole-application totals come from the coordinator census. Each generated B has its existing single stock-verifier load.

| Request | Generation | Verdict | Checker instruction | Processed |
|---|---|---|---|---|
| post-3Uazo3 | generated | refused | B63818: invalid write to stack R10 off=-624 size=8 | 14133 |
| post-BGQq50 | generated | refused | B95100: invalid write to stack R10 off=-880 size=8 | 17013 |
| post-DtnFwf | generated | refused | B64229: invalid write to stack R10 off=-640 size=8 | 12022 |
| post-FAehEo | generated | refused | B95100: invalid write to stack R10 off=-880 size=8 | 17013 |
| post-RuA1jG | generated | refused | B109725: write into map forbidden, value_size=19 off=18 size=1 | 16921 |
| post-T5EMM4 | generated | refused | B58650: invalid write to stack R10 off=-632 size=8 | 11106 |
| post-XJuVim | active_or_queued | pending | B-: pending | - |

New diagnosis post-FAehEo: B95100 writes R3 to R10-880 after the map-value register is read from R10-112; the checker refuses the stack write. Auxiliary-frame follow-up owns this class.

New diagnosis post-T5EMM4: B58650 writes eight bytes at R10-632; the checker refuses this stack write after processing 11106 instructions. The register/branch window is retained in checker-windows.txt.

New diagnosis post-RuA1jG: B109721 loads the .rodata.native. map value (size 19); B109723 adds 18; B109725 stores one byte at offset 18. The checker says `write into map forbidden, value_size=19 off=18 size=1`. The loader JSON returns rc=2 and status=refused. P-side attribution remains open.

vlog-output.tsv retains the requested initial summaries. vlog.py prints accepted for post-RuA1jG because its refusal keywords omit forbidden. verifier-summary.tsv records refused using the loader JSON and the checker instruction window. The summary tool was unchanged.

Verification source identities:

- kprog/verify/gen.py: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
- kprog/verify/verify_guest.py: 8991e944c9c63730bac0b60e84d43ad8ffc7a415.
- kprog/verify/verify_b.cpp: 270188eed92fbcc3152e253a90ba61b86371f2b1.

## Exact next step

Collect post-XJuVim from /workspaces/kprog-raw/aptradd9/generation.log, generation.rc, feed.log and verdicts/. Preserve /var/tmp/kprog-worktrees/kprog-aptradd9 while generation uses it. Wrapper 1305382, generator 1305386, feeder 1308685, HTTP server 1306451; Spark worker 986724 at spark1:/home/yunwei37/kprog-verify/aptradd9/. The feeder sets job.json stop=true when all generated requests are collected. After completion, commit final results, stop only the recorded HTTP server, and wt.sh drop aptradd9. Worktree creation was 2026-12-03T05:30:02Z; TTL three hours.

Then create aptradd11 with wt.sh new aptradd11 and implement masked source-range propagation and independent X22-load handling in kprog/arm64/micro-prog/generate_micro_sim_proofs.py around ARM64_SIM_A64_CMP_LSR32 and kprog/arm64/arm64_sim_local_bpf.h. Start from /workspaces/kprog-raw/aptradd8/range-cfg-attribution.json and evidence.tar.gz. Preserve full W8 and CMP flags, handle masks 0xffffffff and 0xffff, and establish slice-to-CMP def-use over every incoming edge at post-HV0meE +0xbe4. Generate/load newly produced B once each for post-7wxpvs, post-HV0meE, post-RMTm3H, post-bVURI0 and post-lsLPcf. Land only on gain without a lost acceptance among those requests.

This session ends after recording three checker diagnoses. The predecessor generation and worker continue. No production worktree was created, landed or dropped.
