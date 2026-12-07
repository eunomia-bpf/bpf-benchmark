# Compared-scalar full-width frame candidate

Implemented the compared-scalar frame candidate on current master; not landed.
Commits:
9f6fa54ee84eb7f9db2b40868741d1c5ed1fdb17 Preserve full-width compared scalars through private frame spills
a6611f0ffb69ff0e679d521e4814ce22f7660995 Retain current eight-tag frame declarations with saved scalar payloads
436151c1b0b8dcde14fdc0a260394d16162cb2c6 Retain direct interval-compared loads in full-width frame storage
9e66a4cac692a4ab0b0e649b8f6f50cee216c06b Keep compared-register edge liveness explicit
Tetragon retained acceptance: 0/14 before, 0/14 after so far. Representatives: 0/2 before, 0/2 after so far; candidate4 verdicts pending. Other applications outside scope.
Prior B at 36cb6fe769: B21897 stores R1 as u32 to private map offset 8. B22397 compares R2 and establishes 0..1000. No store of R2 occurs in B22397..B22404. B22400 separately reloads u32 into R1, losing the interval. Prior refusal remains B22474/P0x2244, 33,297 processed, stack 440 B / frame 448 B.
Candidate keeps immediate-interval scalar components on full-width frame slots and refreshes explicit outgoing branch edges using the actual compared register; native comparison, flags and source accesses remain. Saved prerequisites restored from 36cb6fe769 with current native-return lowering retained.
Validation: 21 semantic unit checks pass, plus five focused assertions covering direct interval demand, two full-width compared-register edge stores, liveness, terminator placement and implicit-fallthrough exclusion.
First generation exposed a restored tag-word declaration mismatch; fixed at a6611f0ffb. The next generation was stopped before any checker load after MIR showed that interval demands must enter the protected-load channel; fixed at 436151c1b0. All logs and earlier verdicts retained. This task has made zero checker loads so far.
Background pipeline PID 1354892; worktree /var/tmp/kprog-worktrees/kprog-xtetlimit168; raw /workspaces/kprog-raw/xtetlimit168; current source 9e66a4cac6. Started about 2026-12-07T08:50Z; expected completion about 09:00Z (estimate), worktree TTL about 11:29Z. No-wait rule ends this session while the pipeline runs.
Output paths: generation4.exit, pipeline4.exit, candidate4-gen/*/gen.json, candidate2-frames.json, post-*-comparison2.txt, candidate2-load-results-post-*.json, post-*-vlog2.txt, verify-identity.json. Generation runs one process on CPUs 8-19 under 6 GB; guest loads run outside that limit. The driver compares with retained xtetlimit166 B, reuses same B or indexed verdicts, defers busy claims, and loads each newly reserved changed B once.
Exact next step: read generation4.exit and pipeline4.exit, summarize each new checker log with vlog.py, and map emitted comparison/store/reload instructions including widths and actual frame. If either representative gains, generate the other twelve still-refused named requests, compare each with its latest retained B, claim/load/add each changed new B once, then land with wt.sh land xtetlimit168. If neither gains or generation fails, record the measured cause, save/drop with wt.sh drop xtetlimit168 and commit the final receipt. Clean /var/tmp/kprog-tmp/xtetlimit168/gen4 only after its outputs are complete; raw logs stay.
Blockers: no external blocker; current generation and verdict step remain pending. Do not reload any indexed B.
