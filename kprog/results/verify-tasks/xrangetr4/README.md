# Tracee stack-string source invariants

Named Tracee cohort: 5/8 accepted before, 7/8 accepted after; accepted losses 0. Eight changed B received eight first loads and eight durable index verdicts. Each retained native P proof object is byte-identical to its predecessor. programs.tsv records each object, context, source commit, verdict, refusing instruction, processed count and stack size. Other applications retain their coordinator census records; this task measured the named Tracee cohort.

Generated candidate source df7b1e2dae, with zero uncommitted generator diff. Landed commits:

- be4d89e350530d5d795133735c6511d9cc68a889 Preserve exact spill tags and indexed string zero exits
- 994243cde3e9e0ff50a881dd59a2722e832378d2 Discard exact spill facts after memory arithmetic and unresolved calls

The candidate commits before landing were 0dba4e1147 and df7b1e2dae. The landing rebased these changes onto master. The compiler tracks exact full-width reaching spills, intersects valid cells at joins and unions their possible tags. Overlapping writes, unresolved destinations and applicable helper writes discard precise facts. This preserves frame-disjoint destination provenance across the two indexed initializers. The initializer's own store/test exit supplies its terminating zero. Read arithmetic and disjoint memory arithmetic preserve existing zero facts. check_cases.py covers exact/disjoint/overlapping/unknown stores, memory arithmetic, bounded helper writes, read-only map update arguments, both real 64-byte intervals and source-overwrite counterexamples.

Design clause: kprog/docs/design.md, validation step 2: the service specializes the faithful interpreter I to P, compiles it to straight-line B and hands B to the stock verifier. Both changes preserve that interpreter representation. The checker, native P, native execution path and workload have zero changes. Production delta across the two commits: 71 insertions and 11 deletions; the freeze authorization adds one record.

| Request | Before | After | Source evidence |
|---|---|---|---|
| post-1JRXvY | Refused at B33211 | Accepted, 730087 processed, stack 472 | P0x1718 reads RSP+160; the indexed zero exits and later disjoint destinations establish a zero in its existing 64-byte source. |
| post-nQ2pqw | Refused at B22172 | Accepted, 587026 processed, stack 448 | P0x1244 reads RSP+208; P0xd38 zero exit or P0xd3c explicit final zero establishes the existing 64-byte source bound. |
| post-6ZvgvX | Refused at B19953 | Refused at B19955, 14386 processed, stack 416 | P0xdf8 reads [rcx+rdx], selected from RSP+64 at P0xddb. The saved kernel qword at P0xcad/P0xcb0 has no established finite terminating-zero fact. P retains its 4095 iteration limit. |

post-9DzzgJ, post-AbkoOn, post-MvJzrl, post-nSmuIH and post-wupDSy remain accepted. Their earlier first-refusal analyses remain in the xrangetr2 and predecessor receipts. The prior B verdicts remain associated with their original source commits.

Verification uses kprog/verify source from candidate df7b1e2dae; the last verification-tool commit is 508fd438b146880fc4b7de0b44b8087745cb7257. final-verification-identity.json preserves checker/kernel binary hashes and verification source hashes. census-comparisons.tsv compares all eight B with fixed census 252f7ed982; final-checked-decisions compares against the newer xrangetr3 retained objects. final-vindex.jsonl records the eight claims and eight adds. Raw objects and complete logs remain under /workspaces/kprog-raw/xrangetr4/final and final-verdicts. The final check batches load each changed B once.
