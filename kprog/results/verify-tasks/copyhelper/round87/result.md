Copy/fill frame lifetime handoff, round 87

Restored the nine saved candidate commits in the authorized task worktree. The restored source ends at deb03ada91; candidate-commits.txt records every restored hash and the two new candidate commits. No production change has landed.

The retained 504-byte B at 225c923d062e remains refused with processed=16,777,217 and first refusal B572970. B at original candidate 8dd8b1637b remains refused with frame 528 bytes, processed=212,174 and first refusal B128614, an eight-byte spill at fp-528 mapped to P0x1330. This task performed no reconfirmation loads. Spill mappings at P0x1330 and the three qword sites are in /workspaces/kprog-raw/copyhelper87/spill-sites.json. The retained B has zero accesses below fp-504; the restored candidate has 117 accesses at fp-512 or deeper.

Candidate 026da243cc (Reload invariant copy count after iterator calls) reconstructed the exit length with another private-count read. Its compiler PEI diagnostic reports 544 bytes; the packed frame has 68 eight-byte cells and at least 67 simultaneously live eligible cells. That generation was stopped before publishing either per-request artifact, with zero claims and zero loads. Its compiler evidence is retained in frame-evidence.json and before-mir-lifetimes.json. The scratch products for that stopped diagnostic were removed after extracting these records.

Current candidate 64977c9e3f66c6b90c81c55c8a7b103e0c2b6fff (Reconstruct copy comparison from decoded exit induction) derives the final comparison lhs from the final decoded LEA index. The native guard guarantees at least one iteration; the retained LEA and MOV already leave both exit registers at the source values. The entry count is now used only at iterator initialization. The comparison retains its original private-count read and final MOV. Exhaustive lengths 8..4095 (4,088 cases) preserve the ordered qword offsets, exit registers and comparison operands. Checks of all three recognized sites preserve declining an interior entry and missing invariant facts. The two source commits name the faithful-interpreter design sentence and add evidence rows to freeze-open.tsv.

Inherited accepted/total counts, without a new census:

| Application/cohort | Before | After so far |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

The active pipeline is PID/process group 40931, generation PID 40934, started near 22:38 UTC. Estimated completion is 22:54 UTC on 2026-12-05, based on the preceding generation durations. Raw outputs are /workspaces/kprog-raw/copyhelper87/gen-x86, generation.log, loads-<request>.*, load-decisions-<request>.json and completion.json. The driver generates both named requests sequentially, compares each with the retained B using bsame.py, stops before loads on same/retained/busy, and loads only a newly reserved changed B once. It records each actual verdict with vindex add. The 6 GB limit encloses generation only; guest loads are outside it. kprog/verify is unchanged; the candidate HEAD and verify-source.txt bind the verification source. Final verdicts and current-candidate frame measurements are pending.

Exact next step: when completion.json exists, read its two generation identities and load decisions; summarize each actual load with vlog.py and preserve the verdict, processed count and first refusal instruction. Extract the candidate frame and compare its P0x1330 and qword-site lifetimes with the recorded evidence. If the named requests gain, run wt.sh land copyhelper87; otherwise run wt.sh drop copyhelper87 and record the measured cause. Commit the completed receipt through csub/commit.sh and update the coordinator result.md. The worktree /var/tmp/kprog-worktrees/kprog-copyhelper87 remains for its active pipeline and must be landed or dropped within its three-hour TTL. No additional work remains independent of job completion.

Blocker: the corrected candidate has no completed generation/verdict yet. Prior measured frames are 528 bytes for the restored candidate and 544 bytes for the count-reload diagnostic. No external dependency is pending.
