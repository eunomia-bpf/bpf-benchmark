Snapshot 2026-12-04, task xframe40.

Named cohort retained counts: tetragon 0/36 -> 0/36; tracee 0/19 -> 0/19. Six offline objects, zero loads, zero new acceptances, zero production changes landed. Each earlier verdict stays with its original B and source commit.

Candidate commits, saved rather than landed:
- 4b6859dace Expose private representative lifetimes to scalar optimization (3 production lines added, 1 removed; reapplies 190cb27ae3).
- e537c2211d Split complete private frame definitions into independent use webs (104 production lines added).
- 9154ee07da Remove unread nonvolatile private definition webs (12 production lines added, 3 removed).

The worktree started at dca5f7ff8c and was dropped after all jobs completed. Saved commits and diff: /workspaces/kprog-raw/worktrees-saved/kprog-xframe40-20261204T174221Z/. Raw scripts, proofs, objects and compiler logs: /workspaces/kprog-raw/xframe31/xframe40/. No background PID remains.

Implemented per-cell reaching definitions and definition/use-web splitting in reuse_frame_storage. Full direct accesses are joined across all reaching uses. Reads without a complete reaching definition keep their original storage. The final candidate preserves volatile and atomic cells and removes only unread nonvolatile definitions. A branch/loop fixture covers sixteen paths, an original undefined read and an unread store; all read sequences match. Source compilation and whitespace checks pass.

Offline measurements against retained xframe38 baselines (Tracee post-MtIuQx 640 B; Tetragon post-6yvtCV 720 B):
- All-cell Tracee use webs: 8-bit 688 B; 32-bit 688 B.
- Conservative Tracee use webs: 8-bit 648 B; 32-bit 640 B.
- Conservative Tetragon use webs: 8-bit 720 B; 32-bit 728 B.
All six objects compare different with bsame.py. All frames exceed 512 B, so no vindex claim or stock-checker load was issued. The predecessor bests remain 636 B and 720 B; these are separate static measurements.

The all-cell split produced 8,318 additional Tracee cells and 45,632 additional Tetragon cells. Global reaching-definition representations reached the 6 GB process limit; per-cell bitsets completed both splits. Tetragon width facts were then computed on the original cell graph and attributed to individual web write sites: 10,215 webs have an 8-bit proof. Expanded-cell Tetragon liveness reached 6 GB. The conservative variant keeps volatile/atomic annotations in original cells and admits 11 Tracee and 10 Tetragon cells to splitting, compared with 59 and 71 before that exclusion; it removes zero stores on these pilots. The all-cell and conservative artifacts remain separately recorded.

Four compressed split-MIR snapshots and their hashes are retained in raw mir-snapshots/ and snapshot-manifest.json. measurements.json contains the six object comparisons; evidence.json names scripts, input/output hashes and the path check. The other named requests retain the frame-cause evidence in xframe28, xaddrtet, xscalarmem11 and xhelpertet receipts; this session generated neither their source programs nor new checker verdicts.

Exact next step: reduce the expanded all-cell web representation while preserving every volatile access, then apply width facts to those compact webs and measure both pilots. Start from saved e537c2211d and 9154ee07da, kprog/verifier_shaping.py split_frame_webs/reuse_frame_storage, raw webs.py, width-webs.py and reuse-width.py, and the compressed post-{MtIuQx,6yvtCV}-webs.mir.gz snapshots. width-webs.py avoids expanding the width-analysis state by attributing original-graph store facts to web sites. reuse-width.py contains single-pass declaration removal and delayed adjacency symmetry, which completed the Tracee expanded graph. Integrate a fitting faithful variant into a new task worktree, generate with its gen.py, compare with bsame.py, and follow vindex claim/add for each different fitting B before landing on gain.

Blockers: measured frames remain above 512 B; the full Tetragon web graph exceeds the process memory limit. No source-program, kernel, standard-checker or performance setting changed.
