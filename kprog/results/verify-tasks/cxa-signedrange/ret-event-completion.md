AArch64 return-event observation completed

At 2026-12-13T04:37:06Z, post-fSeJSO (generic_retkprobe_event) B generated at d5cce029f0 was refused after 16777217 processed instructions, reaching the 16777216 instruction budget. The checker recorded stack depth 336, total_states 1439199, peak_states 61037 and verification time 4791198326 usec. The exact compressed log, result, context and indexed record are preserved in preceding-observations/.

Controller 433341 automatically advanced to the prepared fill candidate post-vSeBHs (event_execve) at source 97cb77ffcbcafd36d104870d93c1ebfa654f954e. Its first observation began at 2026-12-13T04:37:07Z in guest 445432, with 32 GiB, one worker and a 352-byte rounded frame. No new invocation was dispatched by this continuation.

Candidate 2b7a50ae3e remains queued through cxa-tailinterval/observe.py, before the pair-scan observation. It is preserved and unlanded; recovery/landing and exact-twin association use /workspaces/kprog-raw/cxa-signedrange/land.py and harvest.py after a named acceptance. Acceptance remains 277/349. Linux 6.19.6 ARM64 validation remains outstanding; the observed local release is 7.0.0-rc2+. Only the existing serial observation remains active.
