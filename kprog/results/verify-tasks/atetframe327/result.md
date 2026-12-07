atetframe327: keep the native byte endpoint borrow as an arithmetic scalar.

Candidate commits, pending landing unless state below says landed:
3a45dce1c6 Carry native byte-comparison lowering into the next return-tag step
fa6fccf5c0 Keep the saved link-register tag independent of sibling frame tags
a312c76a92 Express native byte case selection with equivalent arithmetic
46bf5194ef Hoist the invariant native byte comparison equality bound
ac4b170cb8 Use the remaining native length for the byte search exit
a586c07eef Compute the native byte comparison endpoint with unsigned arithmetic
e633967e34 Keep the byte endpoint borrow as an arithmetic scalar
Design: a once-verified, faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
The BPF preprocessing path retains the extracted unsigned borrow through an empty tied operand before endpoint mask calculation. The operand keeps its value; the native endpoint min(X10,100), numeric positions, ordered reads, registers, NZCV and exits are unchanged.
Seven focused tests pass: unsigned endpoint values, modulo exit pairs, entry recognition, byte selection, and 180,992 ordered byte comparisons on each preprocessing path.

Predecessor fc257c0106: refused B94611 / P0x1b70 after 4,377,546 processed instructions, 65,537 jumps; direct frame 464 B, rounded chain 480 B. Most-resumed branches B94602 / P0x1b6c and B94611 / P0x1b70 each have 5,137 visits; outer back edge B94675 has 5,136 visits. Previous 9076e5d87d: B94606 / P0x1b70 / 4,552,149 processed / 65,537 jumps. Previous 853c26a543: B94682 / P0x1bb8 / 4,405,273 processed / 65,537 jumps. The completed predecessor verdict was summarized once, with zero claims or loads.

State: generation running

Named accepted/total before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application totals come from the coordinator census.
Source and verification-tool commit: e633967e346e76baa046922affb90ad1be9b89cc
Exact next step: Read completion.done and completion-state.json. Otherwise read generate.rc and completion.log; resume the first incomplete stage without repeating claims or loads.
Jobs: generate PID 1571068; completion PID 1572333; capture-map PID 1571069. Generation began near 2026-12-07T13:11Z and is expected near 13:22Z; the completion deadline is near 13:38Z. The completion checks frames, compares with the most recent retained B using bsame.py, claims a changed B once, collects and indexes its first verdict, maps the refusal and most-resumed branches, and lands on acceptance or saves and removes the worktree on refusal.
Raw output: /workspaces/kprog-raw/atetframe327/. Spark work directory: /home/yunwei37/kprog-verify/atetframe327. Relay request: spark-relay/req/atetframe327-1.sh. Transfer address: 10.42.1.20:57327.
