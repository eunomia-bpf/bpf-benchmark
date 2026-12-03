# Context provenance through guarded tag merges

Production commit: ea6a463042acdf8a3846c3b3ad45255492f57a6b. Generation commit: 920c9bb5de62164f2d68a7618a6e1b18cbdfd1d1. Verification tool commit: c6db3ef927932077af2c9cbe7b9507c483d222f9. The change adds 86 production lines and removes one in kprog/x86/packet_bounds_ir.cpp. No verification-tool code changed.

| Named application subset | Before accepted/refused | After accepted/refused |
| --- | --- | --- |
| Tracee | 0/14 | 6/8 |
| Cilium | 0/5 | 0/5 retained |
| OTel | 0/1 | 0/1 retained |
| Total named requests | 0/20 | 6/14 |

These are the task's 20 named requests, not application census totals. Six newly generated programs were loaded once each in a 3-GiB x86 guest with two load workers. All six were accepted: post-9f2nfr, post-OiT9nK, post-Vbr8q6, post-WzkiRt, post-j33r6k, post-zfqTcT. Each retained predecessor refusal was B10431, modified context offset 32, processed 2812, stack 120. Each accepted candidate processed 15779 instructions with stack depth 144. The other 14 requests were not loaded and retain their recorded verdicts. programs.tsv lists each request and artifact identity.

The prior candidate was first regenerated on base 70a2f4165d and compared equivalent to its six retained objects; those six loads were skipped. The extended candidate resolves paired pointer/tag PHIs, constant pointer-width arithmetic, and later tag PHIs whose only alternative capable of equaling one is the earlier context tag. Existing guards remain, and B expresses the context field from the original context with a constant displacement. This follows design.md's faithful ISA interpreter requirement. P and the stock checker are unchanged.

For post-9f2nfr, P0x176 adds 32 to RAX, P0x17d retains the sign branch, and P0x17f performs the load. In retained frontend IR, tag %9824 merges zero with %352 while address %9825 remains %9542+32 and %9542 derives from %353. %353 pairs with tag %352. A later tag-one guard on %9850 reaches load %9860 through further pointer/tag PHIs. The earlier candidate could not carry the tag-one fact through the unpaired tag merge back to %352. The extension canonicalizes one additional context load (12 to 13 in the captured input).

The guarded LLVM load remains a volatile load in later compiler IR. The earlier log's R6=0 is a lowered control predicate, and is not evidence by itself that the pointer lost its simulator tag. The post-optimization MIR contains %7212 as the inverse PHI of the %139==1 branch; its false edge reaches the context load. No P-side defect was established.

Boundary checks canonicalized the paired and layered context cases, retained mixed-pointer, unequal-offset and ambiguous-later-tag cases, and terminated on cyclic tags. A final cycle guard was added, followed by fresh generation at the committed source. Each final B compares equivalent to the accepted object; bsame-final.tsv records all six canonical digests. No accepted object was loaded again. Raw generations, logs and compiler fixtures remain under /workspaces/kprog-raw/xctxarg4/.

The named-program gain/no-loss condition is met: six refusals became accepted and the named baseline contained zero accepted requests. wt.sh land rebased the production commit, rebuilt the shared packet-bounds, pushed master and removed the worktree. Application-wide counts remain the coordinator census's responsibility.
