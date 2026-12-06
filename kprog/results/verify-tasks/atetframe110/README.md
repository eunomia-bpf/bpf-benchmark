Arm64 Tetragon context tag preservation, 2026-12-06

Candidate c52bd2a375 restores the saved chain ending 8ccf488284 and adds entry-context must facts to the existing whole-program native analysis. Full-width copies, exact native stack cells and direct calls preserve the fact. Partial writes, unknown origins and conflicting joins erase it. Proven pointer tags are emitted at native memory bases and at the context argument of bpf_tail_call; pointer payloads and native helper calls remain unchanged. The lookup-tag emission follows f080b97745. Design: kprog/docs/design.md:24, specialization of the faithful interpreter followed by ordinary static checking.

At native P0x438, x19 is the entry context on every analyzed path. P copies it to x0. At P0x444, x0 retains that context origin and x2 is scalar 3. native-context-facts.json records those instruction facts. The generated source block for P0x444 has the proved ABI tag followed by the existing bpf_tail_call operation. generated-context-evidence.json records the source line. The previous 8ccf488284 B retains its refusal at B57234 with 10,220 processed instructions.

Validation: 31 focused tests pass (5 context, 10 provenance, 6 spill storage, 1 release lifetime, 4 word copy, 5 zero-spill paths). The context tests cover callee-saved copies, complete spill reloads, partial and overlapping writes, conflicting joins, direct-call returns and emission only from a must fact.

| Application / named scope | Accepted before | Accepted after on landed source |
| --- | --- | --- |
| Tetragon, post-BZEDvA | 0/1 | 0/1; candidate verdict pending |
| BCC, Cilium, Katran, OTel, Tracee | 0 named each | 0 named each |

No production change has landed. The other fifteen requests retain their recorded verdicts.

Generation PID 562169; first-verdict pipeline PID 562939. Logs and outputs: /workspaces/kprog-raw/atetframe110/. Generation is limited to 6 GiB; the Spark1 guest load is 16 GiB and runs outside that limit. The pipeline first records direct frame accesses and compares against the retained 8ccf488284 B with bsame.py, then claims the indexed B. A same comparison or retained/busy claim skips the load. A reserved changed B gets one load; collect.py indexes its verdict. Expected generation completion is around 05:53Z (previous generation 328.3 s), followed by relay launch and the first load. Expected outputs: generate.rc, emitted-frame.json, comparison.txt, claim.rc, pipeline-state.json, load-results.json, vlog.txt, results/atetframe110-001/.

Exact next step: after pipeline.done exists, read pipeline-state.json, emitted-frame.json, comparison.txt, claim.rc and load-results.json. If accepted, land c52bd2a375 with wt.sh land atetframe110 and continue the remaining fifteen still-refused requests. If refused, record the new first instruction and source mapping beside the indexed verdict, then save/drop atetframe110. Never reload a retained B. If the pipeline reports an error, correct that step and keep its existing reservation. The worktree is /var/tmp/kprog-worktrees/kprog-atetframe110, created around 05:39Z, and must be landed or dropped before 08:39Z.

Session ends with detached work running under the no-waiting rule. There is no external blocker.
