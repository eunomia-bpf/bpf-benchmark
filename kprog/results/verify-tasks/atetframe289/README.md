atetframe289: unsigned scalar-tag normalization at the LDP lowering.

Production candidate: 7658dfaf67887b3397e47fdf2968ab3b14120e6e — Normalize saved scalar tags with unsigned arithmetic.
Saved dependency candidate: b96f997d406b8f33e3432b52c602f63a25ed96cd.
Design basis: kprog/docs/design.md describes a faithful ISA interpreter specialized to the target program.

Retained predecessor verdict: b714e2b883 B refused at B90959 / P0x1974 after 16777217 processed instructions, frame 480 B. b96f997d406b B is bytecode-equivalent and retains that verdict. Earlier 912472dc2b B refused at B23606 / P0x196c after 16777217 processed instructions, frame 456 B. No predecessor claim or load was repeated.

Change: normalize saved scalar tags 11 and 12 using unsigned zero tests and register constraints. Every other byte tag retains its value. Native instructions, stack bytes, pointer tags and value intervals retain their semantics.
Validation: 41 focused tests pass. Exhaustive normalization covers all 256 byte tags; target compilation contains no conditional branch for normalization. Initial test failures and subsequent fixes remain in the raw logs.

State: generation-and-completion-running; error: None.
Candidate frame: pending; instructions: pending.
Comparisons: [].
Candidate load verdicts: [].
Candidate first-refusal mapping: {}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Read complete.json after completion exits. The driver compares B against atetframe287, claims a different B, loads a reserved B once in a 16 GiB Spark guest, records instruction evidence, and lands a gain or saves and drops the candidate. Finish only an incomplete step.
Background PIDs: {"generate": "1305988", "completion": "1306652"}. Raw output: /workspaces/kprog-raw/atetframe289.
Generation is expected within ten minutes of launch, followed by the Spark load in 5–15 minutes. Completion deadline: 35 minutes after launch.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe289; completion lands or saves and removes it. Generation is limited to 6 GiB; guest memory is 16 GiB. Transfer port 57289; pod address 10.42.1.20.
Blockers: no landed acceptance for the named request.
