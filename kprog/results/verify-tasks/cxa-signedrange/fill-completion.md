AArch64 fill observation completed

At 2026-12-13T05:44:48Z, post-vSeBHs (event_execve) B generated at 97cb77ffcbcafd36d104870d93c1ebfa654f954e was refused after 16777217 processed instructions, reaching the 16777216 instruction budget. The checker recorded stack depth 344, total_states 928770, peak_states 1096140 and verification time 4033054164 usec. The exact compressed log, result, context and indexed record are preserved in fill-completion/.

Controller 433341 automatically advanced to process-filter post-5sOQk2 at candidate 2b7a50ae3e6527eb3c25f229b538d740f48f0845. Its first observation began at 2026-12-13T05:44:51Z in guest 461203, with 32 GiB, one worker and a 256-byte rounded frame. signedrange-first-observation.jsonl records that invocation. No additional invocation was dispatched by this continuation.

Candidate source remains preserved and unlanded. On named acceptance, /workspaces/kprog-raw/cxa-signedrange/land.py recovers and lands source through the task worktree procedure; harvest.py associates exact native-input twins. Pair-scan remains next in the existing serial callback. Acceptance remains 277/349. Linux 6.19.6 ARM64 validation remains outstanding; local release is 7.0.0-rc2+. Only the existing serial observation remains active.
