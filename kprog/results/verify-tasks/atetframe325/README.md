atetframe325: unsigned arithmetic for the native byte comparison endpoint.

Candidate commits (production and focused tests; pending landing):
44ae8401fe Carry native byte-comparison lowering into the next return-tag step (restored 124504ba78).
f33a07fb76 Keep the saved link-register tag independent of sibling frame tags (restored b2c5396e9f).
060aab9db5 Express native byte case selection with equivalent arithmetic (restored 1c9d3ac214).
b68e90d55a Hoist the invariant native byte comparison equality bound (restored cf41b8a5d5).
789a8f930a Use the remaining native length for the byte search exit (restored 9076e5d87d).
fc257c0106af03a414ee246d0e90c63848d4f9fa Compute the native byte comparison endpoint with unsigned arithmetic.
Design: a once-verified, faithful ISA interpreter specialized to the target program (kprog/docs/design.md).

Retained B at 853c26a543: refused at B94682 / P0x1bb8 after 4,405,273 processed instructions and 65,537 jumps.
Retained B at b3dc2b98df: refused at B94607 / P0x1b70 after 4,291,128 processed instructions and 65,537 jumps.
Retained B at 9076e5d87d: refused at B94606 / P0x1b70 after 4,552,149 processed instructions and 65,537 jumps; direct frame 464 B, rounded chain 480 B. Read its completed pipeline once; zero repeated claims or loads.
The measured instruction computes min(X10,100). For unsigned a, (~a & (a-100)) >> 63 is the subtraction borrow bit: it is one precisely for a<100, including across bit 63. Its negation selects exactly a or 100. The candidate preserves the endpoint, numeric iteration positions, native memory order, registers, NZCV and exits.
Seven focused tests pass: 10,209 endpoint values, 10,121 modulo exit pairs, shape and outside-entry coverage, all 256 case selections, and 180,992 ordered byte comparisons on each preprocessing path.

State: changed B first verdict recorded; committed candidate saved and worktree removed
/workspaces/kprog-raw/atetframe325/results/atetframe325-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B94611	The sequence of 65537 jumps is too complex.	processed=4377546	stack=464
Named counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: fc257c0106af03a414ee246d0e90c63848d4f9fa
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json; compare the first refusal, P mapping, processed and jump counts with B94606 / P0x1b70 / 4552149 / 65537 and B94682 / P0x1bb8 / 4405273 / 65537. Continue at the measured instruction preserving native semantics. If reserved elsewhere, read the owner verdict without another load.
Jobs: generate PID 1555478; completion PID 1556784; capture-map PID 1555479; load-server PID 1564081. Generation began near 2026-12-07T12:55Z and is expected near 13:06Z; completion deadline near 13:23Z. The detached completion checks frames, compares with bsame, reserves a changed B once, collects and indexes its first verdict, maps the first refusal and jump count, lands on acceptance, otherwise saves and removes the worktree, then commits the receipt.
Raw output: /workspaces/kprog-raw/atetframe325/.
