atetframe330: preserve the native byte endpoint interval during iterator conversion.

Candidate commits, pending landing unless state below says landed:
a7fb3491f8 Carry native byte-comparison lowering into the next return-tag step
2a2e667239 Keep the saved link-register tag independent of sibling frame tags
1e7a6c264c Express native byte case selection with equivalent arithmetic
f93066ab9a Hoist the invariant native byte comparison equality bound
ef89729801 Use the remaining native length for the byte search exit
b8eb5f1fa1 Compute the native byte comparison endpoint with unsigned arithmetic
605e7174ab Keep the byte endpoint borrow as an arithmetic scalar
4305c7d70f Retain the constant logical shift in native byte endpoint lowering
c0fa419b47 Preserve the native byte endpoint interval during iterator conversion
Design: a once-verified, faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
The exact endpoint min(X10,100) is converted through unsigned char before the iterator integer conversion. Its native value fits in one byte; ordered reads, registers, NZCV and exits remain unchanged.
Seven focused tests pass: unsigned endpoint values, modulo exit pairs, entry recognition, byte selection, and 180,992 ordered byte comparisons on each preprocessing path.

Predecessor a9e4ab1d51: refused B94622 / P0x1b70 after 4,683,121 processed instructions, 65,537 jumps; direct frame 464 B, rounded chain 480 B. Most-resumed branches B94620 and B94622 / P0x1b70 each have 5,128 visits; back edge B94674 has 5,127 visits. Earlier fc257c0106: refused B94611 / P0x1b70 / 4,377,546 processed / 65,537 jumps; most-resumed branches B94602 / P0x1b6c and B94611 / P0x1b70 each 5,137 visits. Previous 9076e5d87d: B94606 / P0x1b70 / 4,552,149 processed / 65,537 jumps. Previous 853c26a543: B94682 / P0x1bb8 / 4,405,273 processed / 65,537 jumps. The completed predecessor verdict was summarized once, with zero claims or loads.

State: changed B first verdict recorded; committed candidate saved and worktree removed
/workspaces/kprog-raw/atetframe330/results/atetframe330-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B94623	The sequence of 65537 jumps is too complex.	processed=4715861	stack=464
Named accepted/total before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application totals come from the coordinator census.
Source and verification-tool commit: c0fa419b470aefc12dc2e1461713ac051bd8bbc4
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json. Compare its first refusal, P mapping, processed count, jump count and most-resumed branches with a9e4ab1d51 B94622 / P0x1b70 / 4683121 / 65537 and fc257c0106 B94611 / P0x1b70 / 4377546 / 65537 and 9076e5d87d B94606 / P0x1b70 / 4552149 / 65537. Continue at the measured instruction preserving native semantics. For a busy reservation, read the owner verdict without another load.
Jobs: generate PID 1605643; completion PID 1606390; capture-map PID 1605644; load-server PID 1614295. Generation began near 2026-12-07T13:43Z and is expected near 13:54Z; the completion deadline is near 14:08Z. The completion checks frames, compares with the most recent retained B using bsame.py, claims a changed B once, collects and indexes its first verdict, maps the refusal and most-resumed branches, and lands on acceptance or saves and removes the worktree on refusal.
Raw output: /workspaces/kprog-raw/atetframe330/. Spark work directory: /home/yunwei37/kprog-verify/atetframe330. Relay request: spark-relay/req/atetframe330-1.sh. Transfer address: 10.42.1.20:57330.
