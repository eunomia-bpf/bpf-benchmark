atetframe286: compose fixed shifts for packed stack-tag reads.

Production candidate (saved dependencies until landing):
b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a — Compose fixed shifts for packed stack tag reads; retains saved candidate 912472dc2b source and tests.
Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to the target program.

Predecessor B at 912472dc2b097d7d88ffc58c7eb6be0e926fda5d: refused at B23606 / P0x196c after 16777217 processed instructions, frame 456 B. The processing stop is the variable right shift while extracting the packed tag nibble for an LDP. Earlier processing-limit stops remain recorded in atetframe284. No predecessor claim or load was repeated.

Lowering: select the same packed tag nibble through four fixed shifts and scalar bit selections. Paired cell storage, tag values, stack contents, native instructions and their intervals retain their semantics. Forty focused tests pass, including every tag slot at capacities 32, 64, 128, 256, 512 and 1024 bytes across 256 patterns, with storage unchanged.

State: generation-and-completion-running; error: None.
Candidate source: b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a.
Frame evidence: {}.
Comparisons and verification source: [].
Candidate verdicts: [].
Candidate instruction evidence: {}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Read complete.json after the completion process exits. It compares B, claims a different B, loads once in a 16 GiB Spark guest, records instruction evidence, and lands a gain or saves and drops the worktree. Finish only an incomplete step.
Background PIDs: {"generate": "1279531", "completion": "1279887"}. Raw outputs: /workspaces/kprog-raw/atetframe286. Generation is expected within ten minutes of launch, then the Spark load in 5–15 minutes. Completion deadline: 35 minutes after launch.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe286. Completion lands or saves and removes it. Generation has a 6 GiB limit; the guest has 16 GiB. Transfer port 57286; pod address 10.42.1.20.
The first grouped test invocation reported two import-path errors. Adding the existing test directory to PYTHONPATH ran all forty tests successfully. Both logs remain recorded.

Blockers: no landed acceptance for the named request.
