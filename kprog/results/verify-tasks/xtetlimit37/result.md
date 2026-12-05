Commits: 5921ae89d5 Preserve the counted-loop candidate for x86 state analysis (saved, not landed); 9517776092 Specialize saved-cell matching to the requested load width (saved, not landed).
Tetragon named cohort: 0/14 -> 0/14 accepted; retained 14/14 refused. Other applications outside scope.
Completed: analyzed the existing capture and all four controlling edges; restored the candidate; implemented equivalent width-specific matching; 2,304 semantic checks passed; generated one B; bsame different; claim exit 1 reserved; loaded once; indexed refusal at B32331/P0x2359, processed 16,777,217, frame 512 bytes.
Retained B at 28fc145d62 stays refused at B43028. Candidate B at 9517776092 has its own refusal. No new capture or retained-B reload.
Static counts: bytecode slots 70,282 -> 61,741; conditional jumps 15,047 -> 12,715; stack loads 15,038 -> 10,404.
Saved worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit37-20261205T230714Z. No worktree or background jobs remain.
Exact next step: restore 5921ae89d5 plus 9517776092; use the retained xtetlimit36 capture to prove reaching scalar stores/tags/lifetimes for P0x234d/P0x2351/P0x2355/P0x2359 (RSP+0x40..0x4c); preserve exact-width scalar representatives for proven stores; generate, compare against B at 9517776092, claim, load changed B once, and land on a named gain. No second capture or repeated ordinary load of either indexed B.
Blocker: processing limit persists; no infrastructure blocker. Full evidence is in kprog/results/verify-tasks/xtetlimit37/README.md and /workspaces/kprog-raw/xtetlimit37/.
