aframe152: arm64 Tracee word-9 candidate verdict and source mapping

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee, vfs_writev_magic_return).
Candidate: b87596916c7ca29a0f4a55df44a4125b9e694a9b — Keep the arm64 word-9 stack tag independent.
Verification source: 7557b629fb.
Prior receipt: 3936b02c107d9a898c4994d51cbe89c792e97552 — Record arm64 packed-tag evidence and word-9 lowering candidate.

The relay aframe151-4 returned exit 0 and Spark driver PID 1854117. Its uploaded archive is /workspaces/kprog-raw/aframe151/aframe151-batch-151-result.tar.gz. The postprocessor indexed the first load at 2026-12-06T05:43:02Z, saved the candidate, and dropped its worktree successfully. A read-only index lookup reports match=true, matching_loads=1, verdict=refused. B_digest=e35bb67d3f95400b841b30dd1d329400b36e22329ab8709878ec7f88abf1f819; key=48d50e88f727cfa7e2772365a9d0b6ae45790f947dd55d90792294a3061d8b77.

B at b87596916c was refused after 16,777,217 processed instructions; stack frame 424 bytes. The first refusal instruction is B9785, r6 &= r0, mapped by the retained object's BTF line row to P0x3318, strh w10, [x11, w9, uxtw]. The source row is the 2-byte stack write at __a64_sp + 0x68 + (u32)x9. The checker reports its instruction-processing limit; the instruction and native mapping localize the next state measurement. No per-instruction state histogram for this candidate was collected in this task.

The candidate is absent from origin/master and remains saved at /workspaces/kprog-raw/worktrees-saved/kprog-aframe151-20261206T054302Z. The predecessor receipt is on origin/master. Upload-server PID 557574 and diagnostic-server PID 546938 have exited; no server needed stopping. No task worktree remains, and no background job remains for this task.

Tracee named cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused. Other applications: zero generations and zero loads; totals remain with the coordinator census. aframe152 performed zero generations, claims, and guest loads and made no production change. The prior different-B comparison and indexed verdict remain recorded beside their source commit.

Exact next step: Restore saved candidate b87596916c through wt.sh in the next task, then run its one permitted diagnostic state capture (not another ordinary load). Histogram the visits and differing scalar, offset, and packed-tag states around B9785 / P0x3318, compare the states entering the halfword stack-write tag update, and choose the next semantics-preserving lowering change from that measurement.
Blocker to landing: the named candidate remains refused at the processing limit.

Evidence: instruction-evidence.json, index-lookup.json, counts.tsv; retained checker log /workspaces/kprog-raw/aframe151/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz. Raw evidence stays under /workspaces/kprog-raw/aframe151/ and /workspaces/kprog-raw/aframe152/.
