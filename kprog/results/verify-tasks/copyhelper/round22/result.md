# Defined arm64 auxiliary stack representatives

Production candidate 05b672c5bfa4e8125edeadabe7c0d6bfae297e91 landed as b135caacbe: Define initial arm64 auxiliary stack representatives. Production change: three added lines and two removed lines in kprog/verifier_range_shaping.h. Design: faithful ISA interpreter specialization preserves observable memory accesses and control flow. Auxiliary cells start with a defined representative; architectural stack bytes and tags keep their existing initialization and stores. Tagged reads select representatives written by the corresponding native stores. This defines merged compiler live ranges that can spill before tag testing without changing native memory values.

One named refused request generated one changed B. bsame.py reported different; vindex lookup found no verdict and claim permitted one first load. B at 05b672c5bf accepted on Spark1 with 807099 processed instructions and stack depth 376. Its landed production patch is b135caacbe. The earlier B at 8edc23b6d2 retains its refusal (R3 !read_ok at B376, 1006119 processed, stack 376). Accepted requests were neither generated nor loaded. Verification-tool commit: 508fd438b146880fc4b7de0b44b8087745cb7257. The guest identity, source identity, context, retained-object comparison and indexed result are attached. Narrow/wide auxiliary store-read semantics and architectural-byte independence passed 65536 cases compiled with -O2 -Wall -Werror.

Counts, latest task cohort before -> after (19/43 -> 20/43):
- arm64/tetragon: 0/2 -> 0/2
- arm64/tracee: 12/31 -> 13/31
- x86/tetragon: 0/2 -> 0/2
- x86/tracee: 7/8 -> 7/8

The two inspected processing-limit requests keep their round21 verdicts and B objects. post-H1lcV9: B16209, 16777217 processed, stack 216. post-BGQq50: B43586, 16777217 processed, stack 424. The prior saved counted-region candidate recognized two and three disjoint numeric regions respectively; both retained the processing-limit refusal. These are recorded compiler-analysis limits, with no new claim of a P-side semantic defect. prior-refusal-evidence.json retains the exact instruction excerpts.

Next step: start with post-H1lcV9's one-byte recovered read at B16209 in /workspaces/kprog-raw/copyhelper21/generated3/arm64_qemu_corpus_19700101_000002_713901-post-H1lcV9/trusted_arm64.bpf.o and /workspaces/kprog-raw/copyhelper21/verdicts2/arm64_qemu_corpus_19700101_000002_713901-post-H1lcV9.log.gz. Map that read to native control flow; use kprog/verifier_shaping.py arm64_counted_region_plan and /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper21-20261204T131211Z for the prior comparison-entry/disjoint-region work. Prove the copy stop count and page-fault behavior before changing the remaining loop lowering; generate only the still-refused named requests and load changed B once. post-HH7346 is now retained accepted and stays out of subsequent generation/load lists.

Raw data: /workspaces/kprog-raw/copyhelper22/. All generation, transfer, collection and guest processes finished. The task worktree was landed and removed. No infrastructure blocker remains.
