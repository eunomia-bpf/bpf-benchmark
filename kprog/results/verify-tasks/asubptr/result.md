Status: incomplete; six newly generated B loaded once, six stack refusals, zero accepted. No production commit landed.
Candidate: 290685531a3d1c69472be80c7936d3b53983325e, saved by reaper at /workspaces/kprog-raw/worktrees-saved/kprog-asubptr-20261203T190714Z/0001-Preserve-materialized-arm64-addresses-in-zero-branch.patch.
Tracee cohort: 0/6 -> 0/6; no application-wide census.
Exact next step: create a fresh task worktree, recover the saved patch, inspect /workspaces/kprog-raw/asubptr/after-B-lines.txt and verdicts/*.log.gz around B61927 (compiler stack write -520), and narrow the pass 2 zero-test shaping using /workspaces/kprog-raw/asubptr/narrow.py as an unapplied draft. Generate changed B, bsame.py against original and candidate B, then load each new B once. The P CBZ at 0x1364 is recorded in B-to-P.txt and instruction-evidence.txt; no P-side defect is established.
Receipt: kprog/results/verify-tasks/asubptr/README.md and its supporting files.
Background jobs: none. The Spark guest powered off; the transfer server and mistaken shared-master gen2 process tree were stopped. Candidate B, logs and identities are kept under /workspaces/kprog-raw/asubptr/.
