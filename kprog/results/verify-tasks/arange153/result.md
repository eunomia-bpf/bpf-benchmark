Receipt: kprog/results/verify-tasks/arange153/README.md.

Collected both first-load results already queued by arange152. No B was regenerated or loaded by this continuation; no claim was repeated. Source 26279d88d5 / fbeb27cf07 remains unlanded. Verification source c65d03ba6587a59916d4e33853e8757c12664b10.

post-3JT6pR and post-7d0EC6: static frames 576 -> 504 B, rounded to 512 B; bsame.py different; original claims reserved; first loads refused at B15418 after 16,777,217 processed instructions. Both results are already indexed under arange152. B15418 maps to generated line 8197, the unsigned-minimum relation block associated with P0xafc/P0xb00; source-line matching passed for both B. The refusal position identifies where the processing budget ended; it does not by itself identify the largest state contributor.

post-fSeJSO and post-pzCbRM: static frame 472 B, rounded 480 B; indexed arange147 refusal at B36279 after 16,777,217 processed instructions retained without a new load. The preceding ffac362139 diagnostic measured P0x16b4 at 4,955,334 instruction visits and P0x1680 at 1,876,737; those counts stay with that B.

No named acceptance gain; no production change landed. arange152 and arange153 worktrees were saved and removed at 2026-12-06T21:53:34Z. Restored copies of the candidate commits were 3d9813b70d and 1fe53f61ea. Their originals remain 26279d88d5 and fbeb27cf07. Saved records are under /workspaces/kprog-raw/worktrees-saved/kprog-arange152-20261206T215334Z and kprog-arange153-20261206T215334Z. Collected-load server PID 419448 was stopped after both collection markers existed. No background job was started by this continuation.

Counts before -> after: Tetragon 0/17 -> 0/17; Tracee 1/6 -> 1/6; arm64 census reference 263/349 -> 263/349; named requests 0/4 -> 0/4.

Exact next step: restore 26279d88d5 then fbeb27cf07 through wt.sh in a fresh task worktree. Capture one instruction-visit histogram for the retained post-3JT6pR B from arange152 (no verdict reload or repeated claim), using arange151's counter runner adapted to arange152-load/ws and arange152-001.tsv. Attribute that histogram to the matched generated source. Use the measured P0x944 and P0x16b4 groups together for the next faithful lowering change while keeping each static frame at most 512 B. Generate only still-refused named requests; compare with bsame.py, reuse indexed matches and load each eligible changed B once.

Remaining obstacle: the pair fits the frame bound and reaches the checker processing limit. The new pair's visit distribution has not been measured. No pending collection, active task worktree or local server remains.
