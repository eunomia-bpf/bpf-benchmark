atetframe318: equivalent arithmetic for native byte case selection.

Candidate commits:
Restored 07ea518fc0 as ac4acf598bae57152b9078e06d36b1577cab3c7e.
Restored 853c26a543 as acc7504897.
8d55453bb01db0bcbfa3cd6e7f691a63c31140f6: Express native byte case selection with equivalent arithmetic.
Design: a once-verified, faithful ISA interpreter specialized to the target program.

Retained B at 6391bd5e8d: refused at B222136 / P0x1d48 after 2,797,109 processed; frame 472 B, rounded chain 480 B.
Retained B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed; frame 464 B, rounded chain 480 B. The jump-complexity diagnostic is attached to the native equality backedge (comparison P0x1bb4). Native proof mapping is in proof-loop-mapping.json.
The recognized loop's two byte conditional selections are represented by unsigned arithmetic. Values, flags, read order and exits are preserved. Four focused tests pass, including all 256 byte values and 103,424 ordered native comparison cases for both preprocessing paths.

State: changed B first verdict recorded; committed candidate saved and worktree removed
/workspaces/kprog-raw/atetframe318/results/atetframe318-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B94639	The sequence of 65537 jumps is too complex.	processed=4626261	stack=464
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: 8d55453bb01db0bcbfa3cd6e7f691a63c31140f6
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Compare with B94682 / P0x1bb8 / 4405273 and B222136 / P0x1d48 / 2797109; restore the saved candidate chain and change the next measured native value. A busy claim requires the owner verdict before any load.
Jobs: generate PID 1504916; completion PID 1507500; load-server PID 1512601. Generation expected near 2026-12-07T12:12Z, completion deadline near 2026-12-07T12:30Z.
Raw output: /workspaces/kprog-raw/atetframe318/.
