# Exact stack-string source zero

Named Tracee requests: 7/8 accepted before and 8/8 after; accepted losses 0. Seven candidate B are identical to the retained xrangetr4 B under bsame.py and retain those verdicts. One changed B received one first load and one durable index verdict. Application-wide counts remain with the coordinator census.

Production commit: 6be405e9d8d812b40763872bdf179e63c6f92ee3. Candidate generation and verification source: 5532e04de8. Last verification-tool change: 508fd438b146880fc4b7de0b44b8087745cb7257. candidate-verification-identity.json records source and binary hashes. Native proof objects for all eight requests are byte-identical to their xrangetr4 predecessors.

For post-6ZvgvX, B at the xrangetr4 candidate df7b1e2dae was refused at B19955, corresponding to P0xdf8. It processed 14386 instructions with stack depth 416. B at 5532e04de8 was accepted, processing 146690 instructions with stack depth 416. post-6ZvgvX.after.log.gz preserves the new result; the prior result remains in kprog/results/verify-tasks/xrangetr4/.

P0x19 stores a literal zero dword at RSP+0x9c, absolute frame offset -76. P0xddb selects RSP+0x40, offset -168, as the byte-copy source. Thus source byte 92 is zero. The 4095-iteration copy at P0xde7/P0xdf8/P0xe03 reads indices 0 through at most 92, within the 168 bytes remaining in its existing frame. P0xcb0 overwrites source bytes 0 through 7 with an external qword; it leaves byte 92 intact.

The earlier analysis tracked a zero somewhere in the whole interval. A write to any earlier byte discarded that fact, and several read-only helpers also discarded it. The change separately tracks an exact terminal zero byte, preserves it through disjoint writes and helpers with no private-frame writes, and keeps conservative handling of unknown calls and aliases. The generator carries that existing zero into the loop's byte value. The native program, checker, workload and runtime exits retain their definitions.

Design clause: kprog/docs/design.md validation step 2 specializes the faithful interpreter to P, compiles B and submits B to the stock verifier. This change preserves a native literal-zero invariant in that representation. Production delta: 11 insertions, 6 deletions. The four focused cases in check_cases.py check the real interval, replacing its initializer with a nonzero value, an overlapping write and an unknown writer; check-cases.log records success.

programs.tsv lists all eight objects, contexts, generation commits and retained verdict logs. initial-comparisons.tsv compares the initial sweep with fixed census 252f7ed982 and the newer xrangetr4 objects; the newer objects are all identical. The initial sweep produced the retained-object comparisons. post-nSmuIH completed its automatic source-change retry at 5532e04de8; same-source-reuse.json records reuse of that completed generation in the candidate set. All final candidates were generated at clean 5532e04de8. Earlier first-refusal and source analyses for the other seven requests remain in the xrangetr2/xrangetr4 receipts.

All jobs completed. The worktree was landed and removed. Raw artifacts remain at /workspaces/kprog-raw/xrangetr5/.
