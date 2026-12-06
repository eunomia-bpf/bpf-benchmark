Arm64 Tetragon post-JJoagQ: pending.

Candidate 9da16c8dff2b5093a02a4799f3809790f437ac93: Preserve proven arm64 lookup tags at native arithmetic operands.
Restores the saved frame chain ending f080b97745 and extends proven lookup-tag retention from memory bases to register operands, including P0x140 (add x8, x20, x8, lsl #3). Source must analysis supplies the existing nonnull lookup tag; payloads, helper arguments and native arithmetic are unchanged. Unknown, nullable and conflicting origins receive no assignment. Design: faithful interpreter specialization followed by ordinary static checking (kprog/docs/design.md).

37 focused tests passed: 19 provenance/tag tests and 18 spill-storage, lifetime, stack-range and induction tests. Generation alone has the 6 GB limit. The Spark guest uses 16 GiB. The driver compares against retained B at f080b97745 with bsame.py and claims only a different B. Retained/busy claims stop before loading. Each actual load is indexed once with the verification source commit.

Tetragon named request: accepted before 0/1; accepted after at landed source 0/1. BCC, Cilium, Katran, OTel and Tracee: zero named requests each, before and after. Other fourteen Tetragon requests retain their recorded verdicts; application census totals are unchanged until a landed gain is counted.

Current verdict: pending.
No production change landed.
Prior B at f080b97745 retains refusal at B874 after 3,700 processed instructions; prior B at 03c2eab4ed retains refusal after 1,852 processed instructions.

Next step: Read pipeline-state.json and the completed first-verdict evidence. If refused, continue at the measured native instruction from instruction-evidence.json; preserve this indexed verdict and restore the saved candidate chain for a new change.
Raw records: /workspaces/kprog-raw/atetframe111/. Result paths: pipeline-state.json, load-results.json, vlog.txt, instruction-evidence.json.

Background PIDs: {"generate": "565914", "pipeline": "566581", "finalizer": "568417"}. Expected completion by about 2026-12-06 06:11 UTC; the finalizer records the completed verdict and lands on gain, otherwise saves and drops the worktree. Worktree: /var/tmp/kprog-worktrees/kprog-atetframe111. The driver writes the relay request at spark-relay/req/atetframe111-1.sh and the Spark worker PID at /home/yunwei37/kprog-verify/atetframe111/worker.pid.
