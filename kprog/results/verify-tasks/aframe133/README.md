aframe133: close the post-TNNfTY candidate verdict

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Named application cohort: before 0 accepted / 1 refused; after 0 accepted / 1 refused.
Other applications: zero generations and loads in this task; full application counts remain with the coordinator census.

Candidate source and verification-code commit: 5fb93da3b0d9a94bb6f8f9696026123796fd538a, Preserve completed arm64 packed-tag masks during lowering. Its production changes remain saved, unlanded. This task changes receipts only.

Generation exited 0, and the after-generation pipeline exited 0. The executable comparison reports same baece92e8d6c3b734c1b64dc187be41b80affca55ecb4d36afaec7718766aa8a against aframe129. The indexed key 8c3c27d27c1559d123966dac6d07bc55c594d6e1420da79f260e5b790197d9c0 has one matching load and a retained refusal, recorded 2026-12-06T01:14:11.778362+00:00. The same-B path performed zero claims and zero new loads.

B generated at 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971 is refused; the identical B generated at 5fb93da3b0d9a94bb6f8f9696026123796fd538a retains that verdict. The retained log reports 16,777,217 processed instructions and a 440-byte stack frame. First refusal location: B14381, r1 = *(u64 *)(r10 -432), mapped by aframe131's validated retained-source mapping to P0x21d0, cmp w13, #0x2. The processing limit remains the recorded reason. The stop instruction alone does not identify a dominant checking site.

The candidate's measured signed-mask instructions B25942/B25948/B25954/B25958/B25961 at P0x3318 and B26201 at P0x332c are byte-for-byte identical to the retained B. Existing aframe132 branch evidence records 172 visits at each listed P0x3318 branch and 199 at B26201; the existing aframe131 capture aggregates 21,504 visits at P0x3318 and 21,627 at P0x332c. These measurements describe repeated checking at the copy-tail stores. No capture or load was repeated here.

The pipeline saved and removed its worktree at 2026-12-06T01:41:11Z. load-next.log records both actions; load-next.rc is 0. Its same-B path does not write separate worktree-drop.rc or postprocess.done markers, and never enters the Spark postprocessor. The saved patch exists at /workspaces/kprog-raw/worktrees-saved/kprog-aframe132-20261206T014111Z/0001-Preserve-completed-arm64-packed-tag-masks-during-low.patch. No worktree restoration or second drop is needed. PIDs 244471 and 245931 have exited; no load-server PID or relay request was created, so no server needs stopping. No background jobs remain.

Raw evidence: /workspaces/kprog-raw/aframe133; predecessor output: /workspaces/kprog-raw/aframe132; retained log: /workspaces/kprog-raw/aframe129/result/arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.log.gz.

Exact next step: in a fresh task worktree restore the saved candidate, then trace ARM64_SIM_L_TAG_ZERO_MASK through the actual generated frontend and backend for P0x3318/P0x332c before choosing the next lowering change. The focused compile removed a branch, while the full request retained all six measured mask instructions. Check the actual include/substitution path and emitted arithmetic at these sites; preserve native memory order, tag values and fault behavior. Generate only this still-refused request after a source change, compare its B against the retained object, and claim a changed B before its first load. The existing retained B needs no further load or diagnostic capture.
Blocker: the named cohort has no landed acceptance; candidate 5fb93da3b0 produced identical B and remains saved.
