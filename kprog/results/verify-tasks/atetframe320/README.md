atetframe320: hoist the invariant native byte comparison equality bound.

Candidate commits (production and focused tests):
80643312ea: Carry native byte-comparison lowering into the next return-tag step (restored ac4acf598b).
bb4ea008e3: Keep the saved link-register tag independent of sibling frame tags (restored acc7504897).
72b9052bbe: Express native byte case selection with equivalent arithmetic (restored 8d55453bb0).
b3dc2b98dfaeb51fff65718a828498f3de52e061: Hoist the invariant native byte comparison equality bound.
Design: a once-verified, faithful ISA interpreter specialized to the target program.

Retained B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2,797,109 processed; frame 472 B.
Retained B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed; frame 464 B; 65,537 jumps.
Retained B at 8d55453bb0: refused at B94639 / P0x1b70 after 4,626,261 processed; frame 464 B, rounded chain 480 B; 65,537 jumps.
The measured loop has invariant X10. The candidate uses min(X10,100) as its iterator endpoint. It preserves each native head comparison for NZCV on zero-byte exits and restores the equality head register and flags on exhaustion. Values, read order and exits are preserved. Four focused tests pass, including 180,992 ordered comparison cases on both preprocessing paths and all 256 byte case selections.

State: changed B first verdict recorded; committed candidate saved and worktree removed
/workspaces/kprog-raw/atetframe320/results/atetframe320-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B94607	The sequence of 65537 jumps is too complex.	processed=4291128	stack=464
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application counts come from the coordinator census.
Source and verification-tool commit: b3dc2b98dfaeb51fff65718a828498f3de52e061
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Compare with B94639 / P0x1b70 / 4626261 and B94682 / P0x1bb8 / 4405273, each at 65537 jumps. Continue from the new first refusal while preserving native flags, memory order and exits. A busy reservation requires the owner verdict before any load.
Jobs: generate PID 1521888; completion PID 1523540; load-server PID 1532745. Generation expected near 2026-12-07T12:35Z; completion deadline near 2026-12-07T12:50Z. Check completion.done before resuming any missing step. Detached jobs use the first free result path and never repeat a claim or completed load.
Raw output: /workspaces/kprog-raw/atetframe320/.
