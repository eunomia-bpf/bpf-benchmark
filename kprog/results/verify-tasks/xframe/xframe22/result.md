# Frame-representation continuation

Snapshot 2026-12-04T01:53:06.117207+00:00. Source worktree HEAD `ed2137cf68d4f3224089b32730350d3e458443bf`. Production commits landed by this continuation: 0.

Named retained/landed cohort before -> after: Tetragon 14 accepted / 36 refused / 1 generation error -> 14 / 36 / 1; Tracee 0 accepted / 9 refused / 0 generation errors -> 0 / 9 / 0. These are the predecessor cohort counts from `../xframe20/result.md`; application-wide current counts come from the coordinator census. A candidate refusal never replaces a historical acceptance.

The tagword candidate has four first-load refusals, recorded in programs.tsv and vlog-summary.tsv. Each B was compared with retained objects using bsame.py and loaded only after a shared verdict-index miss and claim. The verification source commit is 508fd438b146880fc4b7de0b44b8087745cb7257; per-attempt source hashes and contexts are in programs.json and the raw directory. The worktree and shared verification source hashes matched at 01:52Z. post-JnVyYp remains in generation until its gen.json is published. The initial four results are post-MtIuQx B1/-632, post-cFmuAG B1/-640, post-Gx6qG2 B8/-520, post-EFJCpH B3/-528. The accepted post-Gx6qG2 baseline remains accepted and blocks landing a candidate that loses it.

The queued lifetime candidate removes entry zero stores for named pointer representatives and clears only the tag when a named representative is invalidated. Every read still requires a non-scalar tag; saves write a representative before its tag. The array-backed clearing behavior remains unchanged, including the existing host invocation oracle. This candidate also applies the existing compiler-private frame-storage reuse pass to x86 before spill packing. It implements the design's verification step: specialize the faithful interpreter to P and compile B for the standard checker. P and the checker remain unchanged.

The previous output-lifetime host oracle fails with the same op=0/off=-40/len=0/check=1 in both retained baseline and tagword candidate; the baseline record is lifetime-baseline.log. Its unrelated helper-pointer behavior is unchanged. The queued continuation checks the existing stack-cell-tag and invocation-stack oracles before generating the lifetime candidate.

Exact next step:
1. Inspect `/workspaces/kprog-raw/xframe21/generate.exit`, load.exit, continue.log, and `lifetimes/generate.log` / load.log. The existing continue.sh waits for the tagword generation and loader before applying prepare-lifetimes.py. Preserve those processes; do not start a duplicate generator or load.
2. After a lifetime B appears, its indexed loader compares it with retained B, reuses a same/indexed verdict, and gives each new B one first load. Read one vlog.py line and the refusal excerpts. Fix its next source-shape defect in `kprog/verifier_range_shaping.h`, `kprog/x86/x86_sim_inline.h` and `kprog/verifier_shaping.py`, preserving the actual null facts post-Gx6qG2 needs.
3. On pilot gain without accepted loss, commit the production change in `/var/tmp/kprog-worktrees/kprog-xframe`, land via wt.sh land xframe, then cover all 60 rows in `/workspaces/kprog-raw/xframe/requests.tsv`. If the candidate cannot land, preserve its patch and completed verdicts, drop via wt.sh drop xframe, and commit the final receipt using csub/commit.sh.
4. Worktree TTL expires at 2026-12-04T04:04:17.787291+00:00. Generation completion time is currently unknown: post-JnVyYp's spill-packing pass has no progress counter. The four smaller pilots previously generated in roughly 3-8 minutes each; the lifetime candidate's result times are pending. Reinspect PIDs and output sentinels before resuming.

Active launcher/process records:
- 3308349: load.pid (3308349       1 Ss   18908       45:16 python3 /workspaces/kprog-raw/xframe21/load-pilots.py)
- 3318429: reuse-probe.pid (3318429       1 Ss   650256      40:52 python3 /workspaces/kprog-raw/xframe21/reuse-probe.py)
- 3303623: generate.pid (3303623       1 Ss    3472       47:05 bash /workspaces/kprog-raw/xframe21/generate.sh)
- 3353495: continue.pid (3353495       1 Ss    3524       14:34 bash /workspaces/kprog-raw/xframe21/continue.sh)
- 3314879: frame-watch.pid (3314879       1 Ss   12884       43:04 python3 /workspaces/kprog-raw/xframe21/frame-watch.py)

Raw data: `/workspaces/kprog-raw/xframe21/`. Scratch build products: `/var/tmp/kprog-tmp/xframe21/`. No benchmark timing run occurred.
