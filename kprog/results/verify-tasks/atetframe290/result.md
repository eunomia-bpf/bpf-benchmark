atetframe290: immediate paired stack-tag selection for post-BZEDvA.

Production candidate: 62a911480bfc60c1b0e3e2313277824c8ba25819 — Keep paired stack-tag shifts immediate during arm64 lowering.
Design basis: kprog/docs/design.md describes a once-verified, faithful ISA interpreter specialized to the target program.
The saved 7658dfaf67 ARM64 chain is restored on current master. Allocation helpers are isolated on the ARM64 path; all 19 existing named x86 definitions remain byte-for-byte unchanged.

Retained predecessor: B at 7658dfaf67 refused at B14783 / P0x1968 after 16777217 processed instructions; frame 480 B and 221634 instructions. The retained verdict was not loaded again.
Retained log analysis: 10711 instruction records. B176246–B176260 is a backward loop with 328 visits and native head P0x19b8, in the linked proof object. The loop copies 64-bit words and increments its W9 offset by 8 while comparing the look-ahead offset with W1. At fixed instructions, R1, R2, R3 and fp-184 have 328 distinct observed offsets or increasing bounded scalar intervals. Carried fp-232 records differ in identifier metadata. The retained standard log does not establish a complete live-state snapshot; predecessor-state-evidence.json states that limit.
Change: paired tag cells retain constant stack offsets and their four selection shifts are explicit target immediates (32, 16, 8, 4). Architectural values, stack bytes, pointer tags and flags retain their semantics.
Validation: 41 focused tests pass, including every packed tag slot at six capacities, all 256 scalar-tag normalizations, and target bytecode inspection for variable tag-selection shifts. Earlier failed test logs remain in the raw directory.

State: generation-in-progress; error: None.
Frame measurements: {}.
Comparisons: [].
New candidate verdicts: [].
Candidate instruction evidence: {}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Detached completion.py performs the remaining steps after generate.rc exists: frame.py and prepare-candidate.py; compare with the retained B and honor the claim result. Collect the one permitted changed-B load, record its verdict with collect.py, map it with map-verdict.py, and land if accepted; otherwise save and drop the task worktree.
Background PIDs: {"completion": "1336669", "generate": "1331733"}.
Raw output: /workspaces/kprog-raw/atetframe290.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe290; task worktree TTL is three hours.
Generation is limited to 6 GiB; any guest load uses 16 GiB outside that limit. Expected generation time is within ten minutes of launch; a reserved Spark load normally follows within 5–15 minutes.
Blockers: no landed acceptance for the named request.
