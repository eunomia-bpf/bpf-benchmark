Copy/fill candidate verdict, round 85

Candidate 8dd8b1637b59f1f8715ae7033d623d9f859ce1a4 (Lower guarded qword-copy induction through numeric iteration) generated both named requests successfully. Their source identities began and ended at that commit, with empty source diffs and matching content identity 01d28d08220887d583ece41efe4576693e35aa3438e4929c09a5fcc1f0547b63. Generation took 380.4 and 394.8 seconds. Verification source was the same commit. This session performed zero generations and zero loads.

| Request | Comparison against copyhelper81 | Frame before / candidate | Indexed decision | Verdict |
| --- | --- | --- | --- | --- |
| post-fg2gAp | different | 504 / 528 B | reserved, one load completed and added | refused |
| post-vGBOlO | different | 504 / 528 B | retained | refused; reused the first request's indexed B/context match, zero additional loads |

The first load processed 212,174 instructions. Its first refusal is B128614: invalid write to stack R10 off=-528 size=8. The instruction is an eight-byte write of R8 to fp-528. Its two predecessors write R9 to fp-392 and R5 to fp-504. BTF maps these spill writes to the conditional branch at P0x1330, generated source line 3802; the recorded source text matches the reconstructed C. instruction-evidence.json preserves instruction bytes and mappings. This is a frame-bound refusal, before any verdict about the candidate's state-count effect. The checker's stack summary is 512 B; the executable-section maximum offset is 528 B.

The retained B at 225c923d062e9fffded89eeb79e128cadc31ae17 remains refused with processed=16,777,217, first refusal B572970 and frame=504 B. B at 8dd8b1637b59f1f8715ae7033d623d9f859ce1a4 has its own frame-bound refusal. The earlier measured copy-tail multiplicity remains recorded in round84.

Inherited accepted/total counts, without a new census:

| Application/cohort | Before | After |
| --- | --- | --- |
| Named x86 Tetragon | 0/2 | 0/2 |
| copy/fill | 33/43 | 33/43 |
| x86 Tracee | 7/8 | 7/8 |
| x86 Tetragon | 0/2 | 0/2 |
| arm64 Tracee | 26/31 | 26/31 |
| arm64 Tetragon | 0/2 | 0/2 |

No production change landed. wt.sh drop copyhelper84 saved nine candidate commits and the empty uncommitted diff to /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper84-20261205T221003Z, then removed the worktree. candidate-commits.txt records the nine original hashes. The last candidate commit is 8dd8b1637b59f1f8715ae7033d623d9f859ce1a4. The pipeline and generation PIDs have exited; no background job remains for this task. Compiler intermediates under /var/tmp/kprog-tmp/copyhelper84 were removed after extracting evidence; scratch check JSON files remain under /workspaces/kprog-raw/copyhelper85. Original B, logs and generation metadata remain under /workspaces/kprog-raw/copyhelper84, with the verdict log also in this receipt.

Exact next step: restore the nine saved candidate commits in the next authorized task worktree; compare candidate versus retained compiler spill/lifetime information at the P0x1330 branch and the three recognized qword iterator sites. Correct the measured 24-byte frame increase by shortening or reusing provably disjoint temporary storage while preserving the source length, ordered memory operations and reconstructed exit state. Generate the two still-refused requests from that change, record frames, compare with the retained B using bsame.py, and load only changed B granted a fresh index reservation. The candidate must regain the retained 504-byte frame before its state-count effect can be assessed. The current blocker is the measured 528-byte frame; no external dependency is pending.
