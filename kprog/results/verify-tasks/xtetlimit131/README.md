xtetlimit131: full-run diagnostic launched; no landing.

Saved production commit:
983bec0cf9 Recover measured 512-byte Tetragon lowering candidate.
It restores d2521bbeff, 1a194e5e35, 9052ba85c5 and 89d853c560 on master fd54111d97; 2,192 insertions and 54 deletions across nine paths, including freeze-open rows. Fifteen focused spill-address reconstruction cases pass. No new lowering transformation was made.

Tetragon named retained landed acceptances: 0/14 -> 0/14.
BCC, Cilium, Katran, OTel and Tracee: each 0/0 -> 0/0 named requests.
The retained B at 89d853c560 keeps its processing-limit refusal: 16,777,217 instructions, first refusal B27454/P0x20fd, 512-byte frame. The preceding frame evidence remains 63 peak live cells. No request was regenerated, no ordinary load was made, and no indexed verdict was changed. The other twelve requests remain untouched.

One permitted full-run diagnostic of the retained post-13aOPX B started 2026-12-06T21:52:57Z. PID 423740, driver /workspaces/kprog-raw/xtetlimit131/diagnostic/run.sh, CPUs 12-15, one 16 GiB guest outside the generation memory limit. Expected finish approximately 2026-12-06T22:00Z. At 21:54:48Z it is running. Outputs: diagnostic/{visits.tsv,full-state.log.gz,verdicts,exit,analyze.exit,histogram.json,regions.json,finished.utc}. The probe covers 524,288 B instruction indices and records processed-count/read-error/out-of-range counters. It uses the existing kernel and checker unchanged; this diagnostic adds evidence to the retained verdict.

BTF source mapping reconstructs 2,746 native instructions and matches 2,827 records by exact source line/text. Another 108 records have the same P for every exact-text match within sixteen source lines. Unresolved records remain unmapped. Analysis groups all processed visits by P and by 64/256-byte P regions, separates auxiliary entry probes, and checks the counter total against the terminal processed count. Identity and mapping records are retained.

The worktree was saved and removed at 21:54:48Z: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit131-20261206T215448Z. The diagnostic needs no worktree. This session ends because only the running diagnostic remains.

Exact next step: inspect diagnostic/{exit,analyze.exit,finished.utc,analyze.log}; if completed, summarize its checker log with coordinator/tools/vlog.py, then inspect histogram.json and regions.json. Do not repeat this diagnostic, regenerate the retained B, or claim/load it normally. If analysis failed, correct only analysis against the retained capture. Restore saved 983bec0cf9 in a new wt.sh task worktree on current master; change the leading measured P sites together while retaining scalar/map-value recovery and the <=512-byte frame. Re-measure peak live cells, run affected tests, commit, generate both representatives, compare with bsame.py, and use vindex claim/add for each different B once. Only after a named gain generate the other twelve and land.

Blocker: the retained B reaches the checker processing limit; its leading full-run regions are the pending diagnostic input.
