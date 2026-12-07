Recorded completion of formal263 make check at e21b92f7726cc167fc58b2acc5b0878d8be5cb23.
The existing run finished 2026-12-07T03:22:16Z with exit code 2; its status was inspected once.
Lean build passed: 2,433 jobs. No failing Lean obligation was reported.
First failing check: ARM64 helper ABI, 164 cases, 2 failures; kprog/formal/Makefile:269.
The oracle returns nonzero at kprog/formal/oracles/test_arm64_helper_call_host.c:1263 after the calls at line 1261.
The retained log does not identify the individual failing helper or condition.
Candidate diagnostic locations: CHECK_HELPER assertions at lines 903-912 and output-effect assertions at lines 1252-1255.
Proof modules/theorems before -> after: Cilium 571/4798 -> 571/4798; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4 before -> after: 4/1/1 -> 4/1/1. Retained accepted cohort: OTel 1/1 -> 1/1; Tracee 4/4 -> 4/4.
Inventory source matches the check-launch source for all proof modules, this oracle and the check entry.
Production changes: 0 lines. Proof/test changes: 0 lines. New generations, loads and check runs: 0.
Preserved evidence: check-status.json, check-build.log.gz, check-excerpts.txt, evidence.json and inventory.json in this receipt.
Original log: /workspaces/kprog-raw/formal263/check-build.log.
Exact next step: add condition-specific diagnostics to the ARM64 helper ABI oracle; run only that changed oracle on CPUs 16-19 to identify the failing helper and assertion, then migrate its proof fixture if the expectation is stale. Preserve helper semantics and every theorem name. Run the full make check once after the focused correction passes.
No background jobs were started. Prior make check has exited. The assigned first-failure-recorded stopping condition is complete.
Blocker to full make check success: two aggregate ARM64 helper ABI failures; individual assertions await diagnosis.
