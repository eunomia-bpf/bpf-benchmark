atetframe240: partition the fixed release expansion before allocation.

Commits: 544d7dff408324639ac4d55aeba84b92e93e8cd1 Partition fixed stack release into ordered byte regions (production and freeze evidence); e5a0a4ced0e11127ccfbbb210f7e4fe4b36c4fda Retain private spill and release-region semantic tests (restored dependencies and tests).
Source generation commit: e5a0a4ced0e11127ccfbbb210f7e4fe4b36c4fda. The worktree restores 864034440f and groups fixed releases into eight-byte regions plus residual bytes. Byte reads retain ascending order and independent values; clipping and tag updates retain their semantics. The 69 focused tests pass, including counts 9 and 17, clipped bounds and signed-limit cases. Design basis: kprog/docs/design.md compilation step 2 specializes the faithful ISA interpreter to P and compiles B before ordinary static checking.

Predecessor 864034440f: frame 584 B, 257938 instructions, live private-cell estimate 528 B at block 4453. Its complete.json records saved/dropped source and no load. Retained e15887d196 remains refused (16777217 processed, first refusal B231568/P0x598).
Candidate frame: pending B; instructions: pending. Candidate peak private-cell estimate: pending B at block pending; eligible cells: pending. This estimate describes the packer's CFG, not a minimum-frame proof. Instruction evidence is in frame-evidence.json and live-after-evidence.json.
State: generation. Completion: {}. No new load verdict.
The completion pipeline compares B against retained e15887d196 and predecessor 864034440f using bsame.py. An over-512-byte frame receives no claim or load. A changed eligible B follows vindex claim/lookup/add once. Generation alone has a 6 GiB limit; guest loads have 16 GiB outside that limit. Each load records its verify source commit.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Full application totals belong to the coordinator census.
Background PIDs: {"driver": 837540, "pipeline": 838986}. Outputs: /workspaces/kprog-raw/atetframe240/generate.rc, complete.json, frame-evidence.json, live-after-evidence.json and load-results.json. Generation expected within 2-10 minutes of launch; an eligible Spark result within 5-15 minutes of transfer. The completion pipeline finalizes the receipt and removes its worktree.
Exact next step: Read complete.json after the completion pipeline exits. It measures the frame and live interface, compares against retained and predecessor B, and loads a changed eligible B once under vindex. It lands a named acceptance or saves and drops the worktree. Finish only a missing step; do not repeat a claim or load.
Blockers: Generation and measurement are in progress; no new checker verdict exists yet.
