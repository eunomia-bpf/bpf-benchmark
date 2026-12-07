vfhist9: previous candidate verdict recorded; new production candidate committed and running.

Commits:
469c39d9d6 — Pack direct frame value webs by byte interference (277 production lines, 2 freeze rows; restores 4bc7e32712 into vfhist9).
93ffc00abe — Rematerialize identical global-address frame values (64 added/4 removed production lines, 1 freeze row); unlanded.
a3fd442cac93fa16dab542d9cd133757a7bca2f4 — Record address rematerialization candidate and prior frame verdict (20 receipt files, 581 lines).

Named Tracee post-x5cCW4: 0/1 -> 0/1 after loading previous B once. Historical applications unchanged: Tracee 75/95, Tetragon 18/38, OTel 6/6, total 99/139; no census.
B at 4bc7e32712 refused B369: invalid eight-byte stack write at offset -528; processed 344, stack 512+0. Claim reserved (exit 1), add exit 0. Verify source 49958fd987ad5a50c1838e7caeeab0641b36702c. Previous driver stopped before claim because inner shapes were missing; this task used the retained indexed shapes and completed the missing load. vfhist8 worktree saved/dropped.

Candidate reconstructs equal pure global-address recipes at direct eight-byte reloads. Volatile operations remain, unequal/undefined reaching values remain, and physical definitions/call clobbers invalidate tracked expressions. Sixteen focused checks pass. Clique objects 530, 534, 527, 531 have address recipes; selected-web and final frame measurements are pending.

Active PIDs: 955246 selected clique sites (clique-sites.json, sites.log; expected 02:52 UTC); 958976 frame measurement (frames.json, webs.json, interference.json.gz, diagnose.log; expected 02:51 UTC); 960181 generation then compare/claim/load (gen/, generate.log, candidate-comparisons.json, candidate-completion.json, guest-002/, candidate-vlog.txt; expected 03:00 UTC). All raw paths under /workspaces/kprog-raw/vfhist9/. Scratch /var/tmp/kprog-tmp/vfhist9/; diagnostic baseline /var/tmp/kprog-tmp/vfhist8/baseline.mir must remain while these jobs run.

Exact next step: read those outputs once, summarize guest-002 log with vlog.py, and do not repeat generation/claim/load. Driver already handles bsame comparison, claim exit 0/3 stops, and a single load after exit 1 followed by add. On a named gain, wt.sh land vfhist9. Otherwise preserve the B-specific verdict and measured instruction/frame cause, wt.sh drop vfhist9, then continue from that cause. Commit final receipt updates with csub/commit.sh. Worktree /var/tmp/kprog-worktrees/kprog-vfhist9 remains for these jobs and must land/drop within its 3-hour TTL (created about 02:37 UTC). No production change has landed. Remaining work depends on the running outputs; this session ends under the no-wait rule.
