vfhist17: source-copy qualification implemented; candidate generation and single-load pipeline active.

Production candidate d2ae0c60a1 tracks implicit source-register uses in COPY operations while proving private tag values. Such uses preserve the copied value. Implicit definitions and unknown sources remain outside the qualifying expression. The change follows design.md's semantic specification and specialization of P; it adds no runtime operations. Production delta: kprog/frame_webs.py +6/-1; freeze-open evidence +1 line.

Focused checks: 12 source-definition cases passed, 8 prior spill cases passed, and 8 differential path/input executions passed. The new copy-liveness case failed before the change and passed afterward. Current-master MIR assigns different stack slots from the prior receipt; the initial diagnostic observed 565 value groups and widened slot 540 with values [0,5,6]. Its slot-534 qualification call count was zero. Source-definition and word-store evidence is retained without assigning the old slot number to the new instruction layout.

The first generation completed at restored source 4a55f806c3 in 275.9 seconds and is retained under gen/<request>/attempt-1. It was not loaded. Source identity detected the implementation change; the wrapper's subsequent scratch-directory startup failed because its retention helper also suppressed startup cleanup. The helper now retains only final cleanup. A new generation from committed d2ae0c60a1 is active.

Background pipeline PID 1138684, started 2026-12-07T04:45:56Z; expected generation and load output within about 10-15 minutes. It runs generation under 6 GB, compares source qualification on the resulting MIR, compares B with retained 8d0abd1aac using bsame, and applies the shared claim/add protocol before one stock-checker load outside the generation memory limit. Claim 0 retained and 3 busy stop without loading. The analysis and load have not finished at this receipt.

Outputs: /workspaces/kprog-raw/vfhist17/driver.log; gen/x86_kvm_corpus_20261201_143829_608812-post-x5cCW4/gen.json; candidate-qualification.json; candidate-comparisons.json; candidate-completion.json; candidate-vlog.txt; guest-001/. Compiler intermediates remain under /var/tmp/kprog-tmp/vfhist17 until the source diagnostic finishes. Raw objects, logs and receipts remain on /workspaces.

Retained before -> after: named Tracee post-x5cCW4 0/1 -> 0/1; Tracee 75/95 -> 75/95; Tetragon 18/38 -> 18/38; OTel 6/6 -> 6/6; total 99/139 -> 99/139. No new verdict or census refresh is claimed by this receipt.

Exact next step: after candidate-completion.json exists, read the candidate verdict and candidate-qualification.json. On acceptance, run wt.sh land vfhist17 and record its landed commit. On refusal, record the processed count, first instruction index and corresponding source-definition/offset evidence, then save/drop vfhist17 with wt.sh drop. On generation/index/guest error, continue that step without a second load for any recorded B. Remove compiler scratch when its evidence has been extracted; retain all raw run data. Update this receipt and result.md with the final counts and outcome using csub/commit.sh. The worktree was created near 04:38Z; its three-hour deadline is near 07:38Z.

Candidate commits (not landed):
d2ae0c60a1 Track implicit source liveness operands in private tag copies
4a55f806c3 Widen proven tag value webs before frame placement
2464043656 Preserve path values in zero-extended private tag spills
74a0076394 Carry exact word spill recipes across predecessor blocks
493ceaedf5 Rematerialize exact 32-bit private spill constants
20e4bf8181 Place disjoint helper cells in packed frame tail padding

No external blocker. The remaining dependency is the active generation/load pipeline. No performance or paper work was performed.
