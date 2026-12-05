# arm64 Tracee post-bdmdyi stack-frame continuation

Snapshot 2026-12-05T10:38:54.217432+00:00. Generated at landed master 744c416db4804c725155c5ecae719a9f1af564fd, with a clean production diff. No production change was made. Generation completed in 122.7 seconds, with 1 generated and 0 errors. bsame.py reports different from the retained acensus2 object. The original B retains its refusal at B20925, a four-byte write at frame offset -536, after 7537 processed instructions.

Current direct stack references reach 496 bytes in kprobe/trusted and 40 bytes in .text (the scalar-copy helper). These frames round to 512 and 64 bytes, giving a 576-byte combined bound. direct-stack-summary.json records the largest offset reference counts; full disassemblies and the original refusal context are under /workspaces/kprog-raw/abdframe1/. The current stock-checker observation is pending.

The shared index reserved this changed B for this task (claim exit 1). One guest invocation is running outside the generation-only 6 GiB limit. Its driver PID is 742111, guest PID 742118; expected finish is approximately 2026-12-05T10:50Z, an estimate rather than a timeout. Outputs: /workspaces/kprog-raw/abdframe1/load.log, guest.log, outcome.json and load1/. The existing driver adds an accepted/refused result to the shared index after this invocation. A load error keeps its claim for coordinator reconciliation. Keep this invocation; do not rerun load.py or reload the B.

Named cohort counts: arm64 Tracee before 0 accepted / 1 refused; after 0 new accepted / 1 retained refused / 1 candidate pending. Application totals remain the retained census25 counts: arm64 Tracee 120 accepted / 34 refused, x86 Tracee 132 accepted / 33 refused. No application census was refreshed. No other application was generated or loaded.

Verification-tool commit: 744c416db4804c725155c5ecae719a9f1af564fd. The load uses the recorded arm64 verify-b binary, request metadata and inner shapes in context.json. gen.json records source identity and tool hashes. No performance run occurred.
