xtetlimit132: measured P-region scalar lowering, with native fault-handler precedence restored.

Production candidates, not landed:
21262b5265 Recover measured 512-byte Tetragon lowering candidate (restores 983bec0cf9 on aff9478dc5; nine paths, 2,192 insertions and 54 deletions).
c06c63fa88 Reduce scalar intermediates at measured word-read and Boolean sites (two paths, seven insertions and five deletions).
bbb6919972 Preserve native fault handling before narrow word-read fallback (one path, three insertions and one deletion).
All changes precede stock checking and follow design.md's faithful interpretation. The kernel, checker, native P, images, timing and paper are unchanged.

Tetragon named retained landed acceptances: 0/14 -> 0/14.
BCC, Cilium, Katran, OTel and Tracee: each 0/0 -> 0/0 named requests.

The completed xtetlimit131 diagnostic covers all 59,385 executable B slots with 524,288 counters. The largest visited index is B56721. It has zero read failures and zero out-of-range indices. After separating four auxiliary-entry visits, the counters total exactly 16,777,217, matching the retained processing-limit refusal at B27454/P0x20fd. The 512-byte-frame refusal at 89d853c560 remains recorded.

Leading 256-byte P regions: P0x1d00 4,127,729 visits; P0x1f00 2,944,992; P0x2000 2,682,650. Another 2,892,494 visits remain unmapped. The leading native publication P0x1d30 has 1,107,411 visits. Non-indexed reads P0x1f5b and P0x1d68 have 445,486 and 270,993. Complete region totals and leading instruction identities are in diagnostic-summary.json.

The joint change uses an equivalent XOR-delta packed Boolean assignment and extends narrow MOV32 storage to non-indexed reads. Recognition selects 104 sites, including 87 non-indexed sites accounting for 1,289,933 prior visits. Scalar/map-value source premises, destination widths, fixed versus indexed read routes, and recovery results are retained. All 128 packed assignments agree. Initial differential read tests pass 300 cases per route; corrected recovery tests pass 600 cases per route. All 104 selected sites place the native fault handler before the fallback. Closed-frame P0x2104/P0x211d/P0x1cfa still have unknown cell tags; no scalar premise was added there.

At c06c63fa88, both representatives generate with stable committed source and a generation-only 6 GiB limit. Both measure 488-byte frames and 55,414 slots, versus 512 bytes and 59,385 slots before this task. Peak live cells fall 63 -> 60 (480 live bytes). Both compare different under bsame. post-13aOPX reserves its key, loads once, and is refused at B184/P0x55: R2 invalid memory access scalar; processed 157; checker stack depth 480. post-1O5BCt reuses the same indexed refusal with zero second load. The load's verify identity, claims and durable add are retained. This candidate intercepted the native fault-recovered read before the ordinary handler. bbb6919972 restores that handler's precedence. The earlier refusal remains attached to c06c63fa88.

At bbb6919972, corrected post-13aOPX generation is complete: static frame 512 bytes, 55,564 slots, peak 63 cells / 496 live bytes. Its bsame comparison differs from c06c63fa88. Its new key was reserved and its one stock load is running outside the generation memory limit. The second corrected representative is still generating. Other twelve requests have not been regenerated because no named gain is yet recorded.

Background at receipt time:
PID 482468: corrected representative generation, expected finish about 22:14 UTC, output /workspaces/kprog-raw/xtetlimit132/corrected/{candidate-gen,candidate-generation.exit,candidate-generation.log}.
PID 483526: corrected post-13aOPX first-load driver, expected finish about 22:17 UTC, output corrected/{candidate-load-post-13aOPX,post-13aOPX-add.json,load-post-13aOPX.exit,candidate-load-results-post-13aOPX.json}.
The task worktree /var/tmp/kprog-worktrees/kprog-xtetlimit132 stays at bbb6919972 for these jobs; it was created about 21:58 UTC and must be landed or dropped before 00:58 UTC. Source patches are also retained under /workspaces/kprog-raw/xtetlimit132/saved-candidates/.

Exact next step: after those two PIDs exit, inspect corrected/candidate-generation.exit and corrected/load-post-13aOPX.exit; run corrected/finish.sh from the existing worktree. It preserves completed measurements and the recorded first load, measures packed liveness, compares/claims the second corrected B and loads only a reserved new key. Summarize the corrected logs with vlog.py. On a named gain generate the remaining twelve named requests from /workspaces/kprog-raw/xtetlimit130/remaining-requests.tsv with this worktree's gen.py; compare against retained B, claim/add each changed B once, then land with wt.sh. With no named gain, record the corrected verdict/instruction evidence and save/drop with wt.sh. Commit the completed receipt with csub/commit.sh. Remove remaining task compiler intermediates after measurement. The current session ends because only running jobs remain.
