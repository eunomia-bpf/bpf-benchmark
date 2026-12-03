## atetcopy12

Candidate 2482b89d5e applies continuation10-production.patch and changes the
scalar-read routine from static always-inline to static noinline. The three
production files have 127 added and 21 removed lines; the freeze record adds
one line. Generation and source identity checks passed. The worktree was
saved and removed; the candidate remains unlanded.

Fresh post-3zovZd B was generated and loaded once with kprog/verify commit
7af777daa2130dff6b77289e410a0e3e1cdbb473 and kernel 7.0.0-rc2+.
The checker refuses at its analysis limit: 16,777,217 processed instructions,
last logged B5704, stack 344+0, max_states_per_insn 69, total_states 617256,
peak_states 1395. B5704 adds an offset to a map-value pointer; the log reports
the analysis limit rather than an individual memory-access refusal.

B has 23 scalar-read subprogram calls, a 30-slot subprogram, 8393 main slots,
777 conditional branches and 8 gotol instructions. The native proof object's
SHA-256 remains 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
Restoring the call boundary alone did not resolve this fresh refusal.
In the final loop window R0 is 40; R1 advances 11, 12, 13; B5708 compares
R1 < R0, and the following tag test takes the edge to B5703. The base pointer
retains fixed offset 24 and variable offset 0..122. The compressed full log
and final 45 lines preserve the register and branch evidence.

Named Tetragon baseline remains 0 accepted / 16 refused. This run records
0 accepted / 1 refused / 15 not loaded. The separate retained candidate12
run keeps its 16 accepted / 0 refused result. Application-wide totals come
from the coordinator census. No P-side classification is assigned.

Next: compare this fresh B's B5703-B5712 loop control and the additional
conditional branches against retained accepted candidate12, following the
native predicates and RET-dispatch layout. Start from continuation12-production.patch,
continuation12-refusal-window.txt, continuation12-B-structural-comparison.json,
continuation11-diagnosis.md, and raw continuation11/layout-debug-chain.txt.
Generate changed post-3zovZd and load its fresh B once; after acceptance,
cover the other fifteen. Raw artifacts: /workspaces/kprog-raw/atetcopy/continuation12/.
The own Spark guest powered down. No task generation or load process remains.
