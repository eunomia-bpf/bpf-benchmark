atetframe287: retain constant shifts in packed stack tag selection.

Production candidate: b96f997d406b8f33e3432b52c602f63a25ed96cd — Retain fixed shifts during packed stack tag selection.
Retains saved candidate b714e2b883 and its dependencies. Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to the target program.

Predecessor B at b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a: refused at B90959 / P0x1974 after 16777217 processed instructions, frame 480 B. Its LDP tag selection was recomposed by LLVM into variable shifts. Earlier B at 912472dc2b was refused at B23606 / P0x196c after 16777217 processed instructions, frame 456 B. Both verdicts remain recorded. The predecessor claim and load were not repeated.

Change: preserve the shifted scalar intermediate of each bit selection through an empty register constraint. The four shifts remain constant while selecting the same tag nibble from the same paired cell. Native stack bytes, native instructions, storage and value intervals retain their semantics.
Validation: forty focused tests pass. The tag test covers every slot at capacities 32, 64, 128, 256, 512 and 1024 bytes, across 256 patterns, and preserves storage. The extended test also compiles the dynamic selection for BPF and verifies the generated selection contains no register shift.

State: generation-and-completion-running; error: None.
Frame evidence: {}.
Comparisons and verification source: [].
Candidate verdicts: [].
Candidate instruction evidence: {}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Read complete.json when the completion process exits. It compares against atetframe286 with bsame.py, claims only a different B, loads once in a 16 GiB Spark guest, records instruction evidence, and lands a gain or saves and drops the worktree. Finish only an incomplete step.
Background PIDs: {"generate": "1290637", "completion": "1291186"}. Raw output: /workspaces/kprog-raw/atetframe287.
Generation is expected within ten minutes of launch, followed by the Spark load in 5–15 minutes. Completion deadline: 35 minutes after launch.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe287. Completion lands or saves and removes it. Generation has a 6 GiB limit; the guest has 16 GiB. Transfer port 57287; pod address 10.42.1.20.
Blockers: no landed acceptance for the named request.
