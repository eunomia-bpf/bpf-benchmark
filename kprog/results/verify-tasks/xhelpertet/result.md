Snapshot: 2026-12-04T10:24:53.684299+00:00
Outcome: xhelpertet worktree dropped; candidate 3f64313f27120fb6f7c35b40254cd8168651d1b2 did not land.
Preserved production source: /workspaces/kprog-raw/worktrees-saved/kprog-xhelpertet-20261204T102403Z/0001-Retain-logical-stack-offsets-for-aliased-scalar-read.patch
Tetragon named cohort: before 0 accepted / 10 refused; after retained 0 accepted / 10 refused.
Candidate: 0 accepted / 5 refused / 5 without a candidate verdict. Two distinct contexts were loaded once each; three requests reused indexed verdicts. index-audit3.json confirms all five completed results are indexed.
Completed: post-A3LRBC post-DuDiAg post-FSFcR6 post-JQ9EHS post-LcbOEZ.
Stopped generation: post-PHtzZr post-TwlW9v. Not started: post-V9UXHn post-ZI3mEr post-bcL5ql.

Next step: open a fresh task worktree and continue compiler frame-size preservation from the saved candidate patch. Start with kprog/x86/x86_sim_local_bpf.h:1509 and kprog/verifier_range_shaping.h:104, plus candidate-frame-evidence.json and /workspaces/kprog-raw/xhelpertet/candidate-verdicts/*.log.gz. Both actual loads stop at B0 (eight-byte store at frame offset -536); static generated-frame accesses extend to -720. Preserve the logical stack read/store coordinate correction and reduce generated frame usage without changing P's bytes, helper identity or the checker. The earlier source/helper evidence for all ten requests remains in diagnosis.json.

Generate only still-refused named requests after the next compiler change, compare each B with its latest retained B using bsame.py, claim through vindex.py, and load a different unindexed B once. The five unfinished requests still need candidate generation and their first candidate comparison/verdict. No acceptance was obtained for this candidate.

Active jobs: none. All remaining task processes were stopped by exact PID before wt.sh drop. No completion estimate remains.
Blocker: the candidate's generated stack frame exceeds 512 bytes before the helper condition is analyzed. Ten new candidate verdicts were not collected; five are recorded above.
