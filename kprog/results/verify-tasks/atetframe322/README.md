atetframe322: use the native remaining length for the enclosing byte search exit.

Candidate commits (production and focused tests):
124504ba78: Carry native byte-comparison lowering into the next return-tag step (restored 80643312ea).
b2c5396e9f: Keep the saved link-register tag independent of sibling frame tags (restored bb4ea008e3).
1c9d3ac214: Express native byte case selection with equivalent arithmetic (restored 72b9052bbe).
cf41b8a5d5: Hoist the invariant native byte comparison equality bound (restored b3dc2b98df).
9076e5d87dc8872fb63c85cd546cd4fcde30eddd: Use the remaining native length for the byte search exit.
Design: a once-verified, faithful ISA interpreter specialized to the target program.

B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2,797,109 processed; frame 472 B.
B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed; frame 464 B; 65,537 jumps.
B at 8d55453bb0: refused at B94639 / P0x1b70 after 4,626,261 processed; frame 464 B; 65,537 jumps.
B at b3dc2b98df: refused at B94607 (min(X10,100) at native P0x1b70) after 4,291,128 processed; frame 464 B, rounded chain 480 B; 65,537 jumps. Read the retained pipeline once; zero repeated claims or loads.
Its backward branch B94670 targets B94597, the enclosing search update at P0x1b5c. The retained trace shows X8 increasing (16019 at B94603) while X10 decreases. The source initializes X8=0 and X10=X24; their sum remains X24 modulo 64 bits. Candidate branches on X10==0 at native P0x1b6c and retains the original CMP X8,X24 for flags. The full prefix and byte loop, internal exits and outside entries are checked before matching. Recognition on the actual native proof succeeds (28 fused instructions).
Six focused tests pass: 10,121 boundary/random modulo pairs and external-entry/shape coverage, plus 180,992 ordered byte comparisons on each preprocessing path, registers, flags and all 256 byte case selections.

State: changed B first verdict recorded; committed candidate saved and worktree removed
/workspaces/kprog-raw/atetframe322/results/atetframe322-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B94606	The sequence of 65537 jumps is too complex.	processed=4552149	stack=464
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: 9076e5d87dc8872fb63c85cd546cd4fcde30eddd
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json for the first refusal and P mapping. Compare the count and jumps with B94607 / P0x1b70 / 4291128 and B94682 / P0x1bb8 / 4405273. Continue at that measured instruction, preserving native flags, memory order and exits. For a busy reservation read its owner verdict without another load.
Jobs: generate PID 1539509; completion PID 1540739; capture-map PID 1540225; load-server PID 1549582. Generation expected near 2026-12-07T12:53Z; completion deadline near 2026-12-07T13:15Z. Read completion.done and completion-state.json before resuming. The detached completion records the verdict, lands on acceptance, otherwise saves and removes the worktree, and commits the receipt.
Raw output: /workspaces/kprog-raw/atetframe322/.
