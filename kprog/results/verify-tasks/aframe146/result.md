aframe146: arm64 Tracee candidate verdict completion

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY.
Tracee named cohort before: 0 accepted / 1 refused; after: 0 accepted / 1 refused.
Other applications: zero generations and loads; application totals remain with the coordinator census.

Candidate 5244693ff99860b1d476e76d666ce3c78032d51f — Lower native arm64 copy-tail stores through their stack coordinate — remains saved and dropped.
The aframe145 generation completed with exit 0 in 193.1 seconds under its generation-only 6 GiB address-space limit. Peak memory was not recorded. No guest load ran under that limit.
Its recorded bsame comparison is same, digest 99dcb44ed740dd34a63cdd064561d60aeff2da3ff6cb51574aa97b49cc42158c, against the retained a29ac2f8321f962d915b2729f74561853518b971 B. The candidate therefore reuses that B's refused verdict.
Read-only index lookup confirms key 44f5c7be571e4e191a411d77ae3ca71428197936ea38ee27a31f7cdbaf644b74, task aframe142, matching_loads 1. No claim or load was repeated. The original verification source/tool commit is a29ac2f8321f962d915b2729f74561853518b971.

First refusal stop: B25656, native P0x35f4; processed 16,777,217 instructions; stack frame 440 bytes. The instruction is the signed comparison of R9 against 0xffffffff. Existing BTF and native-comment reconstruction maps its B25654 source anchor to native X25 = X19 + 2896. The original log's last instruction before the processing-limit summary is B25656.
The retained aframe144 capture measured 221,710 visits in P0x3300–P0x333f, including 78,054 / 64,971 / 35,547 visits for the P0x3304 / P0x3318 / P0x332c stores. These remain measured contributors to state growth; the copy-tail stack-coordinate candidate produced identical B.

postprocess.done is absent because the same-B branch in load-next.py skips the new-load callback. continuation.log records completion; worktree-drop.rc is 0, and the saved tree is /workspaces/kprog-raw/worktrees-saved/kprog-aframe145-20261206T044723Z. Candidate 5244693ff9 is not an ancestor of origin/master at the recorded check. No restoration, worktree, production change or landing was needed in this completion step.
This session performed zero generations, verdict loads, claims, index additions and production commits. Generation PID 490849 and continuation PID 491579 have exited; no background job remains.

Exact next step: restore the saved 5244693ff9 chain through wt.sh in the next task. Trace the measured P0x3304/P0x3318/P0x332c store expansions through the emitter and LLVM to locate why the direct stack-coordinate source change produces identical B. Use the retained aframe144 instruction evidence to select the next semantics-preserving lowering change; preserve native memory operations, order, register updates and value intervals. Generate only post-TNNfTY under the generation-only 6 GiB limit, compare against retained B, and claim/load once only if different. Land on the named-request gain.
Blocker: the request retains its processing-limit refusal. This session completes the prompt's measured-cause endpoint; a changed B and acceptance gain remain outstanding.

Evidence: evidence.json, index-lookup.json, bsame.txt, gen.json and vlog.txt in this receipt; original logs remain under /workspaces/kprog-raw/aframe142 and /workspaces/kprog-raw/aframe144. Raw completion record: /workspaces/kprog-raw/aframe146.
