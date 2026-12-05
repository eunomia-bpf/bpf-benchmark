# arm64 Tracee retained-B state capture

Named cohort: post-rLjXt6. Tracee accepted/refused before: 0/1; after: 0/1. Full application counts remain with the coordinator census. The indexed refusal stays attached to B at 9ac7ee282b5420a830d21a43b1ac52e35cc0574e: 16,777,217 processed instructions, B10931, frame sizes 360+40 bytes, rounded call chain 448 bytes.

Restored the cparm1 packed-stack candidate in the cparm2 worktree at 6accddc93f. The production diff is +5/-11 in kprog/verifier_range_shaping.h. wt.sh drop saved it at /workspaces/kprog-raw/worktrees-saved/kprog-cparm2-20261205T153424Z. No production change landed. The retained object was used directly: zero generation, zero new standard-verdict loads, zero new indexed verdicts.

Started the one permitted diagnostic capture on Spark1 (spark-9773), using agenerr21's rotating level-6 logger and 1,073,741,823-byte buffer. The runner verifies all cparm1 input-manifest hashes before starting the guest, including the retained B and request context. It uses the retained kernel image, verify-b, per-request inner maps and verify_guest.py from cparm1's 9ac7ee282b source package. Only logging arguments change. The diagnostic remains separate from the indexed verdict.

Capture and automatic analysis are running. Spark capture PID 1681035; guest launcher PID 1681042. Workspace transfer server PID 1003642; automatic analysis PID 1006338. Expected finish: 2026-12-05 15:45 UTC (estimate). Inspect output existence and process status before continuing.

Raw outputs: /workspaces/kprog-raw/cparm2/cparm2-diagnostic-result.tar.gz, diagnostic/full-state.log.gz, histogram.json, source-map.json, analysis-summary.json, analysis.done and postprocess.log. Spark outputs: /home/yunwei37/kprog-verify/cparm2/run.log, guest.log, full-state.log.gz and identity.json. The automatic postprocessor maps the six most-visited main-program instructions through BTF to generated C and P, then stops the transfer server. Generated boundary B10931 maps to C line 28280, the packed helper-return byte extraction.

Validation: restored patch applies; Python diagnostic, mapper, analysis and server sources compile; retained BTF mapping at B10931 agrees with cparm1. No timing run.

Next: read result.md. The pending diagnostic is the remaining dependency for this session.
