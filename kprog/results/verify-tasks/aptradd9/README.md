# Tracee generation recovery checkpoint

Snapshot: 2026-12-03T05:36:12.148532+00:00. Generator: e32478ccfc636407a288294ed0fb049185f32852, clean source diff. The source includes ff1964cf87, which retains asm-goto block labels during the ordered-MIR round trip.

## Counts

| Application and scope | Before | After this completed request |
|---|---|---|
| Tracee, inherited 44 requests | 0 accepted, 32 refused, 12 generation errors | 0 accepted, 33 refused, 11 generation errors |
| Tracee, post-3Uazo3 | generation error | generated, refused |

The after count updates post-3Uazo3 and retains the other 43 inherited outcomes. Six of the seven requested regeneration jobs continue in one sequential process. This checkpoint supplies no new whole-application census.

## Completed request

post-3Uazo3 (sys_enter_submit) generated in 218.1 seconds from clean worktree source and received one stock-verifier load in a Spark KVM guest. The verifier refused B63818, `*(u64 *)(r10 -624) = r2`, with `invalid write to stack R10 off=-624 size=8`. It processed 14133 instructions and reported stack depth 488+8. The preceding branch window has R1=0 and R2=0 at the store. This is an observed B stack refusal; this checkpoint does not classify the corresponding P access.

The generated B reaches the stock checker where the earlier generation attempt stopped. The retained B was loaded once. No production code changed in this checkpoint.

## Source and retained evidence

Verification source commits:

- `kprog/verify/gen.py`: `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
- `kprog/verify/verify_guest.py`: `8991e944c9c63730bac0b60e84d43ad8ffc7a415`.
- `kprog/verify/verify_b.cpp`: `270188eed92fbcc3152e253a90ba61b86371f2b1`.

The batch verification-tool manifest hashes verify_guest.py and the arm64 verify-b binary. snapshot.json hashes P, B, the checker log, and verification sources. evidence.tar.gz keeps the checker result and short register window, generation metadata, inherited final results, kernel identity, guest log, and job scripts. Raw files remain at /workspaces/kprog-raw/aptradd9/.

## Exact next step

Consume generation.log, feed.log, and verdicts/ under /workspaces/kprog-raw/aptradd9/. Preserve /var/tmp/kprog-worktrees/kprog-aptradd9 while its generation process uses it. The worktree was created at 2026-12-03T05:30:02.041013+00:00 and expires after three hours. generation.pid, feed.pid and server.pid identify the task's processes; the Spark worker is /home/yunwei37/kprog-verify/aptradd9/spark-worker.py on spark1, pid 986724. The feeder packages newly generated B once each and exits after generation.rc exists and every generated program has a result. It sets job.json stop=true so the Spark worker exits. After all jobs finish, save their final results, stop only the recorded HTTP server pid, and drop this unchanged worktree with wt.sh drop aptradd9.

Then start a new task worktree for masked range propagation in kprog/arm64/micro-prog/generate_micro_sim_proofs.py:1497 and ARM64_SIM_A64_CMP_LSR32 in kprog/arm64/arm64_sim_local_bpf.h:3041. Start from aptradd8/range-cfg-attribution.json and aptradd8/evidence.tar.gz. Preserve the full W8 and flags, use the native slice masks 0xffffffff/0xffff, cover the independent X22 load, and establish slice-to-CMP def-use on every incoming edge. Generate fresh B for post-7wxpvs and post-HV0meE plus the four predecessor acceptances. The earlier LDRH does not dominate all entries at post-HV0meE.

The completed inherited cohort also has generation errors post-BiOXhs, post-Z0EyHT, post-Zu6W0y, post-jJaGUV and post-leyAZW beyond the seven named in the preceding snapshot. Their generation metadata is retained in the evidence archive. Remaining blockers are the unfinished regeneration results, B stack refusals, complexity refusals, and the two recorded range refusals. P and the stock checker remain unchanged.
