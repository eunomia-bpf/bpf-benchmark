xtetlimit117: production candidate 0ea653a4fb committed, unlanded; first-verdict pipeline running.
0ea653a4fb Specialize immutable frame restores with packed Boolean publication (9 paths, +1995/-54; new step 58 lines).
Counts: Tetragon 0/14 -> 0/14 retained landed acceptances; other applications untouched.
Derived saved-value/tag facts and selected 31 fixed-frame restores, including all six requested sites. Preserve current saved tags (the three requested slots' writers have scalar | map-value mask 65), exact comparisons, modulo arithmetic and lifetime endpoints.
Focused checks pass native selection, second-overlapping-write rejection and all 128 packed Boolean cases; syntax checks pass.
Running PID 90008: /workspaces/kprog-raw/xtetlimit117/run.sh, started 2026-12-06T16:43:44Z, expected finish about 16:53Z. Logs and outputs: /workspaces/kprog-raw/xtetlimit117/{generation.log,generation.exit,frames.json,load-results-all.json,load-driver.exit,*-comparison.txt,*-claim.json,*-vlog.txt}.
Worktree /var/tmp/kprog-worktrees/kprog-xtetlimit117 at 0ea653a4fb; land/drop by 19:00Z. Generation-only 6 GB limit; guest loads outside it. Driver compares xtetlimit114 B and loads each changed reserved B once.
Exact next step: after pipeline completion inspect frame/comparison/load results and summarize actual loads with vlog.py. On a named gain cover the twelve remaining refused requests and land; otherwise map the new refusal, record per-site processed counts, then save/drop. Preserve raw data and remove compiler intermediates after mapping.
Blockers: no external blocker; generation and first-verdict results pending. Session ends under COMMON.md no-wait rule.
