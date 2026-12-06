Candidate 84721d3666 groups ordered arm64 released-byte operations in blocks of 32. It restores the fourteen saved changes through f638546868. Against that saved candidate, production code differs in three lines of arm64_sim_local_bpf.h. Native P, each independent byte input, byte-store order, register updates, helper calls, tag updates and fault paths are preserved.

The completed arange100 diagnostic of retained request 3JT6pR B at cc438c7d68 contains 661,889 instruction visits across 2,032 distinct instructions. B153746–B153751 have 16, 16, 14, 14, 225 and 224 captured visits. B151872–B151935 has 127,892 visits, attributed to native P0xb64; B151894 and its adjacent release-byte operations have 5,896 visits each. The following copy-tail ranges B152640–B152703, B152704–B152767 and B152576–B152639 have 113,802, 102,260 and 71,296 visits. These are counts in the retained final logging window. They identify lowering sites without establishing one sufficient cause of the processing-limit refusal.

The completed capture was reused without another diagnostic load. Its full-state log is compressed under /workspaces/kprog-raw/arange100/diagnostic/. Transfer server PID 252597 was stopped after its command line was checked.

The new release grouping passed 329,225 differential interval cases, including signed extremes, clipped arena boundaries, byte values, independent input count and order, and all tag updates, with undefined-behavior instrumentation. The restored comparison lowering passed 100,256 differential cases and eleven source-contract mutation checks. release-equivalence.json describes the interval partition. candidate-vs-saved.patch records the exact new production difference.

| Application | Accepted before | Accepted after |
| --- | --- | --- |
| Tetragon | 0/15 | 0/15 |
| Tracee | 0/6 | 0/6 |

These are this task's named cohort counts. Both representatives, 3JT6pR and 7d0EC6, retain their cc438c7d68 refusals at B153750 after 16,777,217 processed instructions. Candidate generation and first verdicts are pending; nineteen cohort requests remain ungenerated. No production change has landed.

Generation is running through /workspaces/kprog-raw/arange101/pipeline.sh, PID 264945, in /var/tmp/kprog-worktrees/kprog-arange101 at candidate 84721d3666. Each generation process has a 6 GiB limit; guest loads run outside that limit. The pipeline compares with arange95 using bsame.py, queries the shared index, and schedules only changed, unrecorded B after claim exit 1. Retained exit 0 and busy exit 3 skip loading. Per-load verification code is packaged from kprog/verify at candidate 84721d3666. Raw logs, request contexts and results remain under /workspaces/kprog-raw/arange101/.

Expected generation finish is near 2026-12-06T01:57Z, followed by Spark transfer and first loads. The exact next step is to read generation-exit.txt, comparison-exit.txt, submission-exit.txt, candidate-comparison.json, jobs.json and arange101-00{1,2}-verdicts.json as they appear. Inspect pipeline.log if a completion marker is absent. Each Spark result is indexed by collect.py. Read checker logs through vlog.py, reporting only the verdict, processed count and first refusal instruction.

When both first verdicts are present, retain them with candidate 84721d3666. On a named-request gain, land this candidate through wt.sh land from its task worktree (or restore the saved candidate in the continuation's worktree), then generate the nineteen remaining requests from landed source. Otherwise record the measured refusal and save/drop the candidate. No earlier B is loaded again. Result and process paths also appear in the coordinator result.md.

Cleanup PID 267988 saves and drops the task worktree after the pipeline exits; worktree-drop.log names the saved stack. background.json and result.md record process IDs and the exact continuation.
