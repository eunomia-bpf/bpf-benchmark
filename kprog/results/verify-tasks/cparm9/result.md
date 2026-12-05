# Exact next step

One diagnostic capture is running on Spark1. Runner PID 1711122; guest launcher PID 1711130; Workspace upload server PID 45530. Estimated finish: 2026-12-05T18:04:41.088116+00:00 (estimate). No generation or standard load is pending, and this session acquired no verdict-index claim. Named Tracee accepted/refused remains 0/1 -> 0/1.

Read /workspaces/kprog-raw/cparm9/analysis.done and analysis-summary.json when present. Report the measured hot B instructions, concrete differing registers or stack slots from instruction_evidence, and source_mapping to P. Then reduce the measured cause while preserving P semantics and the 512-byte rounded call-chain bound. If capture has not uploaded, inspect /home/yunwei37/kprog-verify/cparm9/{runner.log,guest.log,runner.pid,guest.pid} on Spark1; preserve the running capture. The retained standard refusal is separate from this diagnostic.

Start code from saved restored commit 75ed06cdd6 (original candidate 0517ff5ce5223b4fe2109310c62d33d260542695) in a fresh wt.sh task worktree. Relevant files: kprog/verifier_range_shaping.h and kprog/arm64/arm64_sim_local_bpf.h. After a measured transformation, generate only post-rLjXt6, compare with bsame.py against the cparm8 B named in capture-manifest.json, claim with vindex.py before a changed-B standard load, and index the verdict. Land only if the named request gains.

Capture scripts: /workspaces/kprog-raw/cparm9/{diagnose.py,analyze.py,map_b.py,postprocess.py,server.py,state_log.c}. Workspace completion paths: cparm9-diagnostic-result.tar.gz, histogram.json, source-map.json, analysis-summary.json and analysis.done in that directory. The runner removes the uncompressed full-state log after gzip; compressed raw records are retained.

Saved worktree path: /workspaces/kprog-raw/worktrees-saved/kprog-cparm9-20261205T173901Z.
