# cparm9: arm64 Tracee state capture

Named Tracee request post-rLjXt6 accepted/refused: 0/1 -> 0/1. Retained B at 0517ff5ce5223b4fe2109310c62d33d260542695 keeps its indexed refusal at B8183 after 16,777,217 processed instructions and its rounded 448-byte frame chain. This session started one diagnostic capture of that exact B; no new standard verdict was recorded.

The cparm8 candidate was restored on master ebc3336a97 as 75ed06cdd6. The restored commit has the same 23 added / 17 removed production lines and two freeze-evidence rows. The task worktree is saved and removed with wt.sh drop. There is no production landing.

The Spark1 capture uses the existing rotating logger and the cparm8 guest package. The runner verifies every packaged input hash before booting; capture-manifest.json identifies the B, its 23,076-instruction main section, and the retained request context. The guest received its diagnostic command. Guest memory is 4 GiB, and generation-process limits are absent from the load.

Raw scripts and outputs are under /workspaces/kprog-raw/cparm9/. The runner compresses the full-state log and uploads cparm9-diagnostic-result.tar.gz. The upload starts analyze.py and map_b.py through postprocess.py, writing histogram.json, source-map.json, analysis-summary.json and analysis.done. The upload server then stops. jobs.json records PIDs and an estimated completion time. The exact next step is in result.md.
