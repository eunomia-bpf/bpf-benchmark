Candidate commits (unlanded):
9cbd3a7fdb Specialize source-proven allocated partial stack stores.
68f8d9be87 Apply fixed partial stores in native subroutine rendering.
c8eca5a797 Retain constant displacements in partial native stack stores.
The 23 restored prerequisite hashes and three new candidates are in candidate-commits.txt.

Validation: 128 focused tests passed across seven files; 13,912 byte/pointer representation cases passed. The named store has four source call contexts with RSP offsets -168/-184/-168/-168, so fixed absolute-address lowering retains the generic operation there. The final displacement-preserving candidate applies to that store. Prior B at 1dfb826b88 retains its indexed refusal, 16,777,217 processed, B159811, 674,285 slots, frame 496 B, rounded chain 512 B.

Counts unchanged: Tetragon named 0/33, application 68/116; Tracee named 0/19, application 132/165. Full 52-request cohort recovered and checked against original xframe61 identities.

Background pipeline PID 104972, expected finish 2026-12-06T11:40Z. Output /workspaces/kprog-raw/xframe108/{generation.exit,generation.finished,load.json,candidate-layout.json,load.exit,pipeline.finished}; log pipeline.log. Generation under 6 GiB only; guest outside limit. Comparison stops on same B; claim exits 0 retained and 3 busy skip, 1 reserved permits one changed-B load and add. No comparison, claim or load yet at handoff.

Exact next step: inspect those outputs and summarize the recorded verdict with vlog.py; land with wt.sh land xframe108 on named acceptance gain, then record landed hashes and continue the remaining refused requests. Otherwise record first refusal/layout/generation evidence, save/drop, and name the next measured compiler change. Keep accepted retained B without regeneration/reload. Worktree /var/tmp/kprog-worktrees/kprog-xframe108 expires 2026-12-06T13:58:15Z; commit patches preserved at /workspaces/kprog-raw/xframe108/preserved-commits/. Remove consumed compiler intermediates after job completion. No external blocker; generation and the dependent comparison/load remain.
