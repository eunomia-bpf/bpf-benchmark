atetframe336: reconstruct the native byte-search position from remaining length.

Candidate commits (pending landing unless the state says landed):
38cc82ead5 Carry native byte-comparison lowering into the next return-tag step
9eba246925 Keep the saved link-register tag independent of sibling frame tags
66ae93de50 Express native byte case selection with equivalent arithmetic
6f54af30f6 Hoist the invariant native byte comparison equality bound
c4cfda4405 Use the remaining native length for the byte search exit
691b99f12e Compute the native byte comparison endpoint with unsigned arithmetic
7c3869e51b Keep the byte endpoint borrow as an arithmetic scalar
7b42ce3035 Retain the constant logical shift in native byte endpoint lowering
9d785d3717 Preserve the native byte endpoint interval during iterator conversion
19b4d3074d Retain the unsigned native endpoint interval at iterator creation
2e673d3b09 Reconstruct native byte-search position from remaining length
Design sentence: a faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
Candidate 2e673d3b09db131c38e8c3332c7ca5c3070f4b56 reconstructs the next X8 as X24-X10+1 modulo 2^64 at P0x1b5c. The single-entry initialization establishes X8+X10=X24. Native X9 advances and X10 decrements as before, and the original CMP retains NZCV. Ordered reads, exits and the full argument domain are preserved.
Seven focused tests pass: two search-induction tests and five byte-comparison tests, including ordered reads, registers and NZCV on both preprocessing paths.

The atetframe333 pipeline completed: its 5a9e43ca8b B matched the indexed atetframe322 refusal. No new claim or load was issued in this session for that B. Retained refusal: B94606 / P0x1b70, processed 4552149, jump sequence 65537, direct frame 464 B. Its instruction is the unsigned endpoint conditional. This is next to the c0fa419b47 refusal at B94623 / P0x1b70, processed 4715861, jump sequence 65537, direct frame 464 B, rounded chain 480 B. Each B keeps its verdict.
The completed c0fa419b47 capture in /workspaces/kprog-raw/atetframe333 has 32740 visits to B94621/B94623. The changing outer fields are R6/native X9 map pointer, R9/native X10 remaining length and fp-176/native X8 position. The most frequent resumed edges B51226->B62423 and B62411->B62423 occur 2048 times each. This task changes X8 reconstruction; the capture is reused without another diagnostic load.

State: changed B first verdict recorded; committed candidate saved and worktree removed
/workspaces/kprog-raw/atetframe336/results/atetframe336-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B93280	The sequence of 65537 jumps is too complex.	processed=4451218	stack=464
Named counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Source and verification-tool commit: 2e673d3b09db131c38e8c3332c7ca5c3070f4b56
Exact next step: Read candidate-instruction-evidence.json and candidate-loop-evidence.json alongside lowering-evidence.json. Compare the first refusal and processed/jump counts with retained B94606/P0x1b70/4552149 and B94623/P0x1b70/4715861. Continue with native X9 map-pointer reconstruction from X20+X8 if the measured states still carry X9 independently, preserving ordered reads, NZCV, full-width arithmetic and a frame chain at most 512 B. Reuse the completed predecessor capture. Busy reservations require the owner verdict without a new claim or load.
Jobs: generate PID 1647128; completion PID 1649729; capture-map PID 1648103; load-server PID 1663233. Generation started 2026-12-07 near 14:35Z, expected near 14:46Z; pipeline deadline near 15:08Z. It records the frame chain, compares with atetframe333 B using bsame.py, reserves only different unindexed B, loads each reserved B once in a 16 GiB Spark guest, indexes and maps its verdict, then lands on acceptance or saves and drops on refusal. Frame chains above 512 B stay unloaded.
Raw output: /workspaces/kprog-raw/atetframe336/. Spark directory: /home/yunwei37/kprog-verify/atetframe336. Transfer: {"ip": "10.42.1.20", "port": 43377}.
