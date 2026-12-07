atetframe334: recorded the numeric-iterator candidate refusal; stable-root scan-pointer candidate is generating.

Unlanded candidate commits:
580ebaf099 Keep nonregister scan roots on their original lowering
ff23b3636b Retain recovered comparison provenance modules and focused tests
2df8351009 Reconstruct native scan pointers from their stable root and index
f40796c4c3 Recover native comparison lowering candidate

B at 37b05d66ce was refused after 16,682,906 processed instructions with the jump-sequence limit of 65,537. Its first endpoint is B63498 / P0x1b30, beside the earlier 2ed32b23be endpoint B63529 / P0x1b64 after 16,777,217 processed instructions. Its heaviest printed backward branch is B63546 -> B63489 / P0x1b24, 7,383 visits. The complete first-load log, its indexed verdict, and source mappings remain under /workspaces/kprog-raw/atetframe332. No claim, first load or capture was repeated. The atetframe332 worktree was saved and dropped.

The new candidate represents the advancing scan pointer as its unchanged root plus the native counter at the original nonflagging ADD. It keeps native 64-bit modular addresses and the access, early-exit, counter and NZCV order. The rewrite requires a stable root, distinct registers, the recognized single-entry induction, and the original unit step. The actual native P0x1b24 lowers to X9=X20+X8; the surrounding difference-induction sites stay at P0x1b20 and P0x1b34. Twelve focused tests pass, including address wrap, unstable roots, aliases, changed steps and an immediate root. Freeze-open rows cite the observed branch and native instruction evidence. Two incomplete compile-only starts were stopped before claims or loads to finish recording the recovered source and the nonregister-root case; their logs stay in raw output.

Named counts accepted/total before -> current: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. The new candidate verdict is pending. Full-application counts belong to the coordinator census.

Background: generation PID 1625581; completion pipeline PID 1625582. Generation is limited to 6 GiB; the Spark guest load is outside that limit. Expected generation by about 14:16Z, then the relay and first load within a few minutes. Outputs: /workspaces/kprog-raw/atetframe334. Source worktree: /var/tmp/kprog-worktrees/kprog-atetframe334, created 14:04:30Z, TTL deadline 17:04:30Z. Transfer address 10.42.1.20:47734. Relay request atetframe334-1 is created only after a reserved claim. Verification-tool commit 6f5979a76ee584e25d5208d04cb6db9d696d782e. No timing run.

Exact next step: after finish-status.json appears, read generate.rc, candidate-bsame.txt, candidate-frame.json, claim.rc/claim.json, load-results.json, vlog.txt, instruction-evidence.json and candidate-loop-heads.json once. The pipeline compares against the most recent retained 37b05d66ce B at atetframe332/gen. It decides equality by the printed bsame word, keeps the previous verdict on same, and claims only a different B whose rounded call-chain frames fit 512 B. Claim exit 1 permits one first load; 0 retained and 3 busy stop. Collection adds its actual verdict to the shared index. Never repeat a completed claim, first load or capture; repair only missing phases. On named acceptance land with wt.sh land atetframe334 and commit completed counts/evidence. On refusal record the first endpoint, processed count and loop heads, then save/drop the worktree. If the chain exceeds 512 B, preserve its frames unloaded and save/drop. The four candidate commits above remain in the object store.

Blocker: generation and its dependent first-verdict phases are running. Only dependent work remains; the session ends under the no-waiting rule.
