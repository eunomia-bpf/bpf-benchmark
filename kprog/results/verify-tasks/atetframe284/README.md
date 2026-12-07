atetframe284: fixed cell selection for packed stack-tag reads.

Production candidates (saved dependencies until landing):
2fc18b9006426c965c5c291397448bdf71f40bca — Retain grouped release source for packed tag read measurement (15 predecessor source/test paths and current opening evidence).
912472dc2b097d7d88ffc58c7eb6be0e926fda5d — Select fixed packed tag cells for stack reads (15 header additions, one deletion; focused executable test and opening evidence).
Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to the target program.

Predecessor B at f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01: refused at B37457 / P0x196c after 16777217 processed instructions, frame 472 B. The processing stop is the right shift used while selecting the packed tag cell for an LDP. Earlier processing-limit stops at B57216 / P0x1950 and B21395 / P0x195c remain recorded. No predecessor claim or load was repeated.

Lowering: select the same packed cell through constant offsets before extracting its original nibble. Paired cell storage, tag values, stack contents, native instructions and their intervals retain their semantics. Seven focused tests pass. The executable tag test checks every slot at capacities 32, 64, 128, 256, 512 and 1024 bytes, across 256 patterns, and checks the storage is unchanged.

State: generation-and-completion-running; error: None.
Candidate source: 912472dc2b097d7d88ffc58c7eb6be0e926fda5d.
Frame evidence: {}.
Comparisons and verification source: [].
Candidate verdicts: [].
Candidate instruction evidence: {}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Read complete.json after the completion process exits. It compares B, claims a different B, loads once in a 16 GiB Spark guest, records instruction evidence, and lands a gain or saves and drops the worktree. Finish only an incomplete step.
Background PIDs: {"generate": "1264944", "completion": "1266441"}. Raw outputs: /workspaces/kprog-raw/atetframe284. Generation is expected within ten minutes of launch, then the Spark load in 5–15 minutes. Completion deadline: 35 minutes after launch.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe284. Completion lands or saves and removes it. Generation has a 6 GiB limit; the guest has 16 GiB. Transfer port 57284; pod address 10.42.1.20.
The pre-commit opening check initially stopped the test addition; current opening evidence was added and the candidate commit passed. The generation started before that commit was stopped and its log kept as generate-before-candidate-commit.log; the candidate generation records the committed source.
Blockers: no landed acceptance for the named request.
