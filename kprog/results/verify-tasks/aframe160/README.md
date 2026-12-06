aframe160: landed arm64 Tracee destination-word update

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
The aframe159 pipeline completed generation, executable comparison, one reserved load, verdict indexing, landing and worktree removal. Its finalize.done records completion; its final receipt is 4bd49cf41cc54c221c53a14c96bf00816e405e34.

B generated at c43726119d9fb89c8028b0843fd720688cfffe3f was accepted: 15,004,437 processed instructions, stack 448 bytes. The retained verdict key is 3f63fc2f6090b704da73eb0a023007a0d8ae8a7985e6c1e73726b44ed5d4f84a. Executable comparison recorded a different B before its first load. Raw comparison, claim, context, indexed verdict and guest log remain under /workspaces/kprog-raw/aframe159/.

The production change landed as 0f7d290a8f7cbad07b8caa82f2d121d0729026f5. This commit is an ancestor of master, and all five candidate-touched files are identical between the generating candidate and landed commit. landing-check.json records this inspection; verdict-summary.txt summarizes the retained guest log.

Named cohort counts: Tracee before 0 accepted / 1 refused; after 1 accepted / 0 refused. Other applications received zero generations and zero loads. Application-wide totals remain with the coordinator census. This continuation performed zero generations, zero claims and zero loads and created no task worktree.

The predecessor's tag checks retain 28,416 destination updates and 1,740,672 sibling reads across 15 capacities. Prior verdicts remain attached to their B and generating commits.

Exact next step: incorporate the landed acceptance into the coordinator census without regenerating or loading this request. No background job or blocker remains for this step.
