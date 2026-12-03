# Tracee generation and stock-verifier collection

Snapshot: 2026-12-03T05:49:46.860690+00:00. Run aptradd9; generator e32478ccfc636407a288294ed0fb049185f32852. Source changes: zero.

| Application and scope | Previous committed checkpoint | Collected checkpoint |
|---|---|---|
| Tracee, inherited 44 requests | 0 accepted / 33 refused / 11 generation errors | 0 accepted / 35 refused / 9 generation errors |

The collected checkpoint updates completed requests and retains all other inherited outcomes. Whole-application counts remain the coordinator census responsibility. Each newly generated B receives one stock-verifier load in the existing Spark KVM guest.

| Request | Inherited generation | Current generation | Stock-verifier result |
|---|---|---|---|
| post-3Uazo3 | generation_error | generated | refused; B63818; invalid write to stack R10 off=-624 size=8; processed 14133 |
| post-BGQq50 | generation_error | generated | refused; B95100; invalid write to stack R10 off=-880 size=8; processed 17013 |
| post-DtnFwf | generation_error | generated | refused; B64229; invalid write to stack R10 off=-640 size=8; processed 12022 |
| post-FAehEo | generation_error | active_or_queued | pending |
| post-RuA1jG | generation_error | active_or_queued | pending |
| post-T5EMM4 | generation_error | active_or_queued | pending |
| post-XJuVim | generation_error | active_or_queued | pending |

The stack-write refusals are B observations for the auxiliary-frame work. The register/branch windows are retained in checker-windows.txt. P-side attribution remains open.

Verification source commits:

- kprog/verify/gen.py: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
- kprog/verify/verify_guest.py: 8991e944c9c63730bac0b60e84d43ad8ffc7a415.
- kprog/verify/verify_b.cpp: 270188eed92fbcc3152e253a90ba61b86371f2b1.

snapshot.json retains source identities, per-request P/B/log hashes and all 44 cohort statuses. evidence.tar.gz retains result JSON, compressed checker logs, generation metadata, kernel manifests, tool manifests and pipeline scripts. Raw data remain in /workspaces/kprog-raw/aptradd9/.

## Exact next step

Pending requests: post-FAehEo, post-RuA1jG, post-T5EMM4, post-XJuVim. Generation wrapper pid 1305382, feeder pid 1308685, HTTP server pid 1306451; Spark worker pid 986724 at spark1:/home/yunwei37/kprog-verify/aptradd9/. Worktree /var/tmp/kprog-worktrees/kprog-aptradd9 was created 2026-12-03T05:30:02Z. Preserve it while generation uses it. Read generation.log, generation.rc, feed.log and verdicts/ first. The feeder sets job.json stop=true after all generated requests receive results. After completion, record final outcomes, stop the recorded HTTP server and drop the unchanged aptradd9 worktree.

Then create the next task worktree. Implement masked source range propagation and independent X22-load handling in kprog/arm64/micro-prog/generate_micro_sim_proofs.py around ARM64_SIM_A64_CMP_LSR32 and kprog/arm64/arm64_sim_local_bpf.h. Start from /workspaces/kprog-raw/aptradd8/range-cfg-attribution.json and evidence.tar.gz. Preserve full W8 and CMP flags; the slice consumes masks 0xffffffff and 0xffff. Establish slice-to-CMP def-use on every incoming edge, including post-HV0meE entries at 0xbe4. Generate fresh B for post-7wxpvs, post-HV0meE and the four predecessor acceptances (post-7wxpvs, post-RMTm3H, post-bVURI0, post-lsLPcf), load each once and land only with gain and no accepted loss.
