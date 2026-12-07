atetframe329: retain the native byte endpoint constant logical shift.

Candidate commits, pending landing unless state below says landed:
d020ec1057 Carry native byte-comparison lowering into the next return-tag step
1e5df33ecf Keep the saved link-register tag independent of sibling frame tags
27060112f8 Express native byte case selection with equivalent arithmetic
53eeae61c8 Hoist the invariant native byte comparison equality bound
278ab9d250 Use the remaining native length for the byte search exit
512fe5f84d Compute the native byte comparison endpoint with unsigned arithmetic
7b31d873b2 Keep the byte endpoint borrow as an arithmetic scalar
a9e4ab1d51 Retain the constant logical shift in native byte endpoint lowering
Design: a once-verified, faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
The endpoint computation uses the existing constant logical-shift operation for its unsigned borrow before endpoint mask calculation. A standalone target compilation has 11 instructions, one logical shift by 63, and zero conditional branches; the native endpoint min(X10,100), numeric positions, ordered reads, registers, NZCV and exits are unchanged.
Seven focused tests pass: unsigned endpoint values, modulo exit pairs, entry recognition, byte selection, and 180,992 ordered byte comparisons on each preprocessing path.

Predecessor fc257c0106: refused B94611 / P0x1b70 after 4,377,546 processed instructions, 65,537 jumps; direct frame 464 B, rounded chain 480 B. Most-resumed branches B94602 / P0x1b6c and B94611 / P0x1b70 each have 5,137 visits; outer back edge B94675 has 5,136 visits. Previous 9076e5d87d: B94606 / P0x1b70 / 4,552,149 processed / 65,537 jumps. Previous 853c26a543: B94682 / P0x1bb8 / 4,405,273 processed / 65,537 jumps. The completed predecessor verdict was summarized once, with zero claims or loads.

State: changed B first verdict recorded; committed candidate saved and worktree removed
/workspaces/kprog-raw/atetframe329/results/atetframe329-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B94622	The sequence of 65537 jumps is too complex.	processed=4683121	stack=464
Named accepted/total before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application totals come from the coordinator census.
Source and verification-tool commit: a9e4ab1d51fa20d1aa493c7bc9e6d2e21e8c7679
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Compare its first refusal, P mapping, processed count, jump count and most-resumed branches with fc257c0106 B94611 / P0x1b70 / 4377546 / 65537 and 9076e5d87d B94606 / P0x1b70 / 4552149 / 65537. Continue at the measured instruction preserving native semantics. For a busy reservation, read the owner verdict without another load.
Jobs: generate PID 1585577; completion PID 1586617; capture-map PID 1585578; load-server PID 1592710. Generation began near 2026-12-07T13:24Z and is expected near 13:35Z; the completion deadline is near 13:54Z. The completion checks frames, compares with the most recent retained B using bsame.py, claims a changed B once, collects and indexes its first verdict, maps the refusal and most-resumed branches, and lands on acceptance or saves and removes the worktree on refusal.
Raw output: /workspaces/kprog-raw/atetframe329/. Spark work directory: /home/yunwei37/kprog-verify/atetframe329. Relay request: spark-relay/req/atetframe329-1.sh. Transfer address: 10.42.1.20:57329.
