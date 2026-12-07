Diagnosed and migrated the ARM64 helper ABI fixture, with helper semantics and theorem names preserved.
0584f8aa1fc13e8b4b36945adb5e9327d28a441d — Report each ARM64 helper ABI oracle assertion with case context (test: +41/-12; production: 0).
194d83c634c7497e3a1089621f60a37efc4fbb8f — Align ARM64 task register helper fixture with its pointer result (test: +2/-1; production: 0).
Diagnostic at 0584f8aa1f: 164 cases, 2 failures; both bpf_task_pt_regs (175), return tag, stack modes 0 and 1, got 6, expected 0.
Assertion site: kprog/formal/oracles/test_arm64_helper_call_host.c:1213 at the diagnostic commit.
The landed helper uses ARM64_SIM_L_HELPER_POINTER_RESULT; its documented result is a pt_regs pointer despite its long declaration.
Fixture now expects ARM64_SIM_TAG_MAP_VALUE; its return bits and argument/clobber/output checks are preserved.
Focused run at 194d83c634: exit 0, 164 cases, 0 failures.
Proof modules/theorems before -> after: Cilium 571/4798 -> 571/4798; BCC, Katran, OTel, Tetragon, Tracee each 0/0 -> 0/0.
Scoped O1/O2/O4: 4/1/1 -> 4/1/1. Retained accepted cohort: OTel 1/1 -> 1/1; Tracee 4/4 -> 4/4.
All 571 application proof source hashes and all scoped witness hashes match the preceding inventory.
Production changes: 0. New bytecode generations and loads: 0. Diagnostic and focused logs are retained in this receipt and on the PVC.
Full make check started 2026-12-07T03:35:39.699543+00:00 at 67abd1464210fefd759af108adcf2d5d211aa7db; stage PID 1040176.
Environment: CPUs 16-19, LEAN_NUM_THREADS=2, RUSTUP_HOME=/usr/local/rustup, CARGO_HOME=/usr/local/cargo, /usr/local/cargo/bin first on PATH.
Status: /workspaces/kprog-raw/formal265/check-status.json; live output: /workspaces/kprog-raw/formal265/check-build.log.
Expected finish estimate: 2026-12-07T04:10:39.699543+00:00, based on the prior 34-minute run; the status file records actual completion.
Exact next step: inspect this running check once its status contains exit_code; preserve its log and report the first remaining failed check, or record full success. Continue proof-fixture migration only at that named failure.
Blockers: none to the assigned step; full check outcome is pending. The focused oracle passes and the full check is running.
