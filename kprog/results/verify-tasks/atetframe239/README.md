atetframe239: reconstruct independently proven private spill lifetimes.

Candidate 864034440ff6af531dcaee563489846061273218: Reconstruct proven private spill lifetimes independently.
Design basis: kprog/docs/design.md compilation step 2 specializes the faithful ISA interpreter to P and compiles B before ordinary static checking.
The candidate restores 6561d7ce95 and records store origins separately from available expressions. Reloads are reconstructed only when every incoming path supplies the same retained root and ordered expression. A store needed by an unresolved reload remains. Affine operations preserve their original wrap order. All 69 focused tests pass, including two new mixed-lifetime semantic tests and one affine wrap test.

Predecessor complete.json: candidate 6561d7ce95 frame 584 B, 257897 instructions, worktree saved and dropped, no claim or load. Retained e15887d196 remains refused at 16777217 processed instructions, first refusal B231568/P0x598; its frame is 504 B.
Latest MIR analysis: 66 packable objects total 528 B and the peak is 528 B at block 4453 (.loopexit962060). Three spill lifetimes reconstruct from slots 38->53 (SRL 3), 49->48 (ADD 264, SRL 3), and 68->61 (SRL 3); all three retain storage for other lifetimes. After reconstruction the same analysis still measures 528 B at block 4453. Evidence includes the block instructions and successors in live-frame-evidence.json and live-after-evidence.json. This is the existing packer's CFG estimate, not a proof of minimum frame size.

Source generation state: complete. Completion: {"accepted": false, "landed_commit": null, "source_commit": "864034440ff6af531dcaee563489846061273218", "state": "complete", "worktree": "drop"}.
Candidate frame: 584 B. Instructions: 257938.
Generation is pinned to 864034440ff6af531dcaee563489846061273218, with this worktree's gen.py and a 6 GiB generation-only limit. The stopped precommit generation attempt produced no loaded verdict. Guest loads use 16 GiB outside that limit. The pipeline compares the candidate with retained e15887d196 and latest 6561d7ce95 using bsame.py; a frame above 512 B gets no claim or load. Changed eligible B follows vindex claim/lookup/add once. Verify source is recorded with any load record.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Full application totals belong to the coordinator census.
Background PIDs: {"driver": "817193", "pipeline": "818746"}. Raw output: /workspaces/kprog-raw/atetframe239. Generation expected 2-10 minutes after launch; eligible Spark result 5-15 minutes after transfer. The completion pipeline finalizes the receipt and removes its worktree.
Exact next step: Restore 864034440f in a fresh task worktree. Partition the release-region SSA interface at block 4453 before allocation. The partial reconstruction removes uses of slots 38, 49 and 68 but leaves a 528 B interface, so another all-slot coloring change has no measured interface gain. Generate post-BZEDvA only, measure its frame, compare retained B, then claim and load an eligible changed B once.
Blockers: last completed candidate frame exceeds 512 B; interface estimate stays 528 B after partial reconstruction.
