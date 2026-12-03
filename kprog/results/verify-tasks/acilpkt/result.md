# Next session

Start from master and create a fresh task worktree with the coordinator's wt.sh. The previous worktree was dropped after diagnosis.

Read this directory's README.md and evidence.tar.gz, then kprog/arm64/micro-prog/generate_micro_sim_proofs.py: entry_skb_headlen_branch, skb_headlen_guards, and the branch/data-load emission in render_program. The input rows are in /workspaces/kprog-raw/acilreg/applications.tsv; select post-JtM20y and post-p6yvsV. Original request P and metadata digests are in diagnosis.json within the evidence archive.

The exact next implementation step is to represent packet data loaded before its native headlen comparison, keeping the same pointer through that comparison. For post-p6yvsV preserve both paths of the headlen >15 / !=15 decision (one-byte access when equal to 15, two-byte access when greater). For post-JtM20y preserve the headlen >= configuration-byte guard; its retained load binds the configuration byte to 14. Treat independent register instructions and the protocol-field store according to their actual effects on packet length and pointer provenance.

Use the task's own gen.py to generate newly changed B for both requests, then perform one stock-checker load per request. Neither request has newly generated or loaded B in this session. Land a production change only after the named programs gain with no named acceptance lost. Do not change P, helper behavior, the checker, or timing data.

Current boundary: diagnosis complete; implementation and new per-program loads remain. No external infrastructure blocker was encountered. This session did not try Spark access. The task prompt's /workspaces/.agent-state/kprog-lanes/coordinator/cx/armfix1/run.sh no longer exists; /workspaces/kprog-raw/verify-fix-armfix1-20261202/ remains available for its retained transfer/guest receipts.
