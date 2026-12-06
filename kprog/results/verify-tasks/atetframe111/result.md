Arm64 Tetragon post-JJoagQ: completed.

Candidate 9da16c8dff2b5093a02a4799f3809790f437ac93: Preserve proven arm64 lookup tags at native arithmetic operands.
Restores the saved frame chain ending f080b97745 and extends proven lookup-tag retention from memory bases to register operands, including P0x140 (add x8, x20, x8, lsl #3). Source must analysis supplies the existing nonnull lookup tag; payloads, helper arguments and native arithmetic are unchanged. Unknown, nullable and conflicting origins receive no assignment. Design: faithful interpreter specialization followed by ordinary static checking (kprog/docs/design.md).

37 focused tests passed: 19 provenance/tag tests and 18 spill-storage, lifetime, stack-range and induction tests. Generation alone has the 6 GB limit. The Spark guest uses 16 GiB. The driver compares against retained B at f080b97745 with bsame.py and claims only a different B. Retained/busy claims stop before loading. Each actual load is indexed once with the verification source commit.

Tetragon named request: accepted before 0/1; accepted after at landed source 0/1. BCC, Cilium, Katran, OTel and Tracee: zero named requests each, before and after. Other fourteen Tetragon requests retain their recorded verdicts; application census totals are unchanged until a landed gain is counted.

Current verdict: refused.
No production change landed.
Prior B at f080b97745 retains refusal at B874 after 3,700 processed instructions; prior B at 03c2eab4ed retains refusal after 1,852 processed instructions.

Next step: Read pipeline-state.json and the completed first-verdict evidence. If refused, continue at the measured native instruction from instruction-evidence.json; preserve this indexed verdict and restore the saved candidate chain for a new change.
Raw records: /workspaces/kprog-raw/atetframe111/. Result paths: pipeline-state.json, load-results.json, vlog.txt, instruction-evidence.json.

comparison.txt: different: rel .relkprobe/trusted sec kprobe/trusted


vlog.txt: /workspaces/kprog-raw/atetframe111/results/atetframe111-001/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ.log.gz	refused	B44819	invalid func unknown#-1	processed=4929	stack=392


No session wait remains. See pipeline-state.json for completion details and worktree-drop.log or landing.log for cleanup.
