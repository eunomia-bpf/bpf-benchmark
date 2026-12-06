aframe132: completed mask-state analysis and candidate lowering

Request: arm64_qemu_corpus_19700101_000002_713901-post-TNNfTY (Tracee).
Named cohort before: 0 accepted / 1 refused. After: 0 accepted / 1 refused.
Other applications: zero generations and loads; application totals stay with the coordinator census.
Retained B at 1a379a3ce081b0a13fb99e560e83b1e1b8ab7971 keeps its indexed refusal: 16,777,217 processed instructions, 440-byte stack, first refusal B14381 / P0x21d0.

The existing aframe131 rotating capture identifies a read-fault observation at P0x36d4: B19067/B19069 read the unspecified input and B19070 branches on that value before the kernel read. P0x36fc has the corresponding observation at B19117. These scalar-read samples share interval bounds after identity normalization; this session preserves their fault behavior.
At P0x3318 the generic indexed halfword store emits packed-tag mask branches B25942/B25948/B25954/B25958/B25961. Each has 172 captured visits. The set-minus-one fallthrough has 60 visits at B25955 and 112 at B25959; their common successors each have 172. P0x332c has the analogous B26201 mask branch (199 visits; 96 visits at its set-minus-one fallthrough). These are measured branch repetitions in the captured buffer, not a sole-cause claim for the processing limit.

Candidate 5fb93da3b0d9a94bb6f8f9696026123796fd538a restores the aframe131 saved induction, copy-tail and tag-update chain and preserves the completed zero mask through instruction selection with an empty register constraint. The mask remains UINT64_MAX exactly for zero and zero otherwise. It adds no memory effect, runtime refusal or condition. This follows design.md's faithful ISA interpreter and pure translation. The existing saved chain remains part of this candidate and has not been landed independently.
The focused clang-18 BPF compile changes one conditional branch to zero. Arithmetic equality passed 4,224 values, including small indices and full-width boundary values. The ordered native copy-tail model passed 3,168 cases covering byte outcomes, overlapping memory, registers, flags and fallback behavior. Python compilation and git whitespace checks passed.

Source and verification-code commit: 5fb93da3b0d9a94bb6f8f9696026123796fd538a.
Candidate verdict: pending. Land exit: none. Drop exit: none.
Stage records: {"bsame.txt": "pending", "claim.rc": "pending", "generation.rc": "pending", "load-next.rc": "pending", "postprocess.done": "pending", "worktree-drop.rc": "pending", "worktree-land.rc": "pending"}.


Raw output: /workspaces/kprog-raw/aframe132. Workspace PIDs: {"generation": "244471", "load-server": "not started", "pipeline": "245931"}.
Candidate Spark path: /home/yunwei37/kprog-verify/aframe132-load; relay request aframe132-1.sh; transfer port 19732. Spark driver PID is recorded by relay res/aframe132-1.out; guest PID is written to that Spark path's guest.pid.
Expected pipeline completion: approximately 2026-12-06T01:55Z (estimate). Worktree TTL ends approximately 2026-12-06T04:32Z; the pipeline owns its land/drop action. The generation process alone has the 6 GB limit.

Exact next step: Read generation.rc, load-next.rc, claim.json, postprocess.done and worktree action logs. The detached pipeline compares against the retained aframe129 B, skips same/retained/busy keys and queues one Spark load only for a reserved changed B. Its postprocessor adds the verdict and lands an acceptance or saves and drops a refusal. Resume only the first incomplete stage after its process exits; preserve any existing claim and completed load.
Blocker: the named request has no landed acceptance; its current stage is recorded above.
