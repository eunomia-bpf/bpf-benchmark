atetframe281: group ordered stack releases at the measured helper wrapper.

Production candidate commits (saved dependencies until landing):
2c63b47758 — Retain word-copy continuation source for grouped release measurement (15 predecessor source/test paths plus current freeze-open evidence).
f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01 — Group ordered stack releases under eight-byte cursors (10 additions, 7 deletions in arm64_sim_local_bpf.h).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Retained B at df7cce5ecc032e2e4a1f6e416a2809f156a11531: refused at B57216 / P0x1950 after 16777217 processed instructions, frame 472 B. The prior processing-limit record at B21395 / P0x195c and prior interval refusal at B56853 / P0x1a04 remain recorded. The new native mapping was obtained by rendering the saved source against its retained proof object; generated line 19109 is the P0x1950 map lookup. The log ends in the helper wrapper's stack-release byte loop at cursor 63, endpoint 80. It reports max_states_per_insn 33, total_states 1204905, peak_states 1230904.

Lowering change: iterate the clipped release interval with an eight-byte cursor and eight fixed ordered inner offsets. Every byte keeps its independent environment read in ascending order. The same intersecting stack words lose pointer provenance. Native instructions, call arguments, source branches and compare flags are preserved. Six focused stack-release and word-copy tests pass; executable release tests include clipped intervals, partial groups, signed endpoints, ordered values and tag updates. The retained predecessor B received no new claim or load.

State: generation-and-completion-running; error: None.
Candidate source: f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01; verification source is recorded per comparison below.
Candidate frame: pending B; instructions: pending.
Comparison: [].
Candidate verdict: pending.
Candidate instruction evidence: {}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application-wide totals remain with the coordinator census.

Exact next step: Read complete.json after the recorded completion process exits; it compares B, claims a different B, performs its first load in a 16 GiB Spark guest, records the verdict, and lands a gain or saves and removes the worktree. Finish only an incomplete step.
Background PIDs recorded at launch: {"generate": "1246729", "completion": "1249044"}. Raw outputs: /workspaces/kprog-raw/atetframe281. Generation expected within ten minutes of launch, followed by a 5–15 minute Spark load. Completion deadline is 35 minutes after launch. Completed state means generation/completion exited. The transfer server stops after result collection.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe281; completion lands or saves and removes it. Generation alone has a 6 GiB limit; the guest has 16 GiB. Transfer port 57281; pod address 10.42.1.20.
Blockers: candidate verification remains outstanding.
