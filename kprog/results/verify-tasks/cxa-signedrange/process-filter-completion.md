AArch64 process-filter observation completed

At 2026-12-13T06:59:50Z, post-5sOQk2 (generic_kprobe_process_filter) B generated at 2b7a50ae3e6527eb3c25f229b538d740f48f0845 was refused after 16777217 processed instructions, reaching the 16777216 instruction budget. The checker recorded stack depth 248, max_states_per_insn 72, total_states 923875, peak_states 805395 and verification time 4467940743 usec. The exact compressed log, result, context, guest console and indexed record are preserved in process-filter-completion/. The accepted control reused its retained acceptance without a load.

Controller 433341 automatically advanced to pair-scan post-xKDiTz at preserved candidate b8ca86492726a2002ba42f900b88e0ddedd925c3. Its first observation began at 2026-12-13T06:59:51Z in guest 470509, with 32 GiB, one worker and a 256-byte rounded frame. pair-scan-first-observation.jsonl records that invocation. This continuation dispatched no additional invocation.

Both candidate sources remain preserved and unlanded. Acceptance remains 277/349. The recorded observation release is 7.0.0-rc2+; requested Linux 6.19.6 ARM64 validation remains outstanding. After a named pair-scan acceptance, cxa-tailinterval/land.py recovers and lands its source through the task worktree procedure; harvest.py associates exact native-input twins. Only the existing serial observation remains active.
