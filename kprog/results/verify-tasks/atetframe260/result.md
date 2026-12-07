atetframe260: predecessor verdict and dead-store lowering candidate

Production candidate (unlanded):
- 2363678f05a739a1aac41f40005264396dceec46 — Canonicalize dead private spill stores before overwrite. Restores saved 50d248947f dependencies; adds dead full-store canonicalization with native values preserved. Thirteen focused tests pass.

Predecessor first-load result:
- B at 50d248947fc8a9738370408cb9b022fee2fff61b refused at B47011/P0x2980 return dispatch, 10,010,225 processed instructions, stack 408 B. Indexed once by atetframe257; zero additional claims or loads here. Saved/dropped, not landed.
- P0x1910/P0x1918: 943 -> 1,014 captured distinct states; fp-312 forms 79 -> 168; fp-192 six constants remain. Earlier B processed 16,777,217 with stack 384 B and its own processing-limit refusal.
- Direct fp-192 traversal from candidate B18875/B18947 reaches replacement stores B19052/B20267 before any direct read. The new pass handles stores of dead private values.
- BTF C lines match at both checkpoints and terminal instruction. Four other differing source rows are recorded and excluded from inferred native mapping.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. The new candidate has no verdict yet.

Running jobs:
- Generation PID 1098386: /workspaces/kprog-raw/atetframe260/generate.sh; outputs generate.rc, gen/<request>/gen.json and trusted_arm64.bpf.o; expected about 04:12Z.
- Pipeline PID 1098387: /workspaces/kprog-raw/atetframe260/continue.py; outputs pipeline-state.json, pipeline.done or pipeline.error, comparison.txt, load-results.json, full-vlog.txt, candidate-checkpoint-states.json and worktree-land/drop.log; expected collection about 04:16Z, deadline about 04:33Z.
- Worktree /var/tmp/kprog-worktrees/kprog-atetframe260; pipeline owns land/drop. Three-hour TTL ends about 07:03Z. Fresh address 10.42.1.20, port 47260; Spark request atetframe260-001.sh will be submitted only for a newly claimed changed B.

Exact next step: read pipeline outcome once without rerunning a completed claim or load; record the new processed count/checkpoint states and confirm land/drop. On refusal at P0x2980, trace the native X30 selector and its saved-stack representation from this indexed load, retaining the other-target return behavior. Complete only missing generation/collection steps if an error occurred.

Blockers: new candidate verdict pending in detached jobs. Receipt kprog/results/verify-tasks/atetframe260/README.md; raw /workspaces/kprog-raw/atetframe260/. No timing or paper changes.
