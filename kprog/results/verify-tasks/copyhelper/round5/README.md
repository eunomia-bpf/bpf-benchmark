# Native counted-copy continuation

Generated all 30 arm64 target/control B from candidate f84d94c24d, based on master 252f7ed982. Production commits are saved in production-commits.txt and drop.log; none landed. Net production/configuration change: 71 insertions, three deletions. The worktree was removed at 2026-12-04T04:43Z after exceeding its three-hour TTL.

A page-bounded 16-byte prefetch candidate failed 308,176 of 8,496,600 compiled semantic cases. Every failure was in the overlapping-memory population; disjoint cases passed. The original recovered-byte body passed all cases. For source [65,0,66,67,68], destination=source+1 and count=3, native execution produces [65,65,65,65,68], returned count 3 and last byte 65. Prefetch produces [65,65,0,67,68], returned count 2 and last byte 0. A bulk representation needs a source/destination separation proof. candidate.patch and the compiled semantic fixtures preserve this evidence.

The saved production candidate keeps the recovered-byte implementation. It recognizes post-store counter increments, selects its existing runtime bound/tag contract and matches definitions across alignment NOPs. Externally entered NOPs remain pattern boundaries. 348,486 compiled emitted-loop cases passed for bytes, overlap, suffix, counts, last byte, both exits and NZCV; 32 runtime-contract cases passed. Native post-tOqwks a8240 now matches across three NOPs.

The post-store-only pilot made three first loads: post-DdXTqg and post-tOqwks reached the analysis limit; control post-MK9IhI remained accepted. The NOP candidate's first batch made eight first loads. programs.tsv and counts.tsv record candidate verdicts and pending loads. Retained unchanged B/context pairs reuse their verdicts; actual completed observations are added to the shared index.

retained-before-after.tsv separately counts named request IDs with an accepted retained artifact in the starting ledger plus this task's own accepted observations. It includes post-DdXTqg from adjumps and post-HtW7P2 from atrrange. These exact B/context associations remain retained. This table is not a master-source census and does not assign acceptance to unlanded source. The separate accepted control is post-MK9IhI. x86 source and its ten retained requests have no changes from this candidate.

Phase identity files name the verification launcher commit, actual verify-b binary digest and archived load inputs. The guest uses the retained Spark kernel and recorded maps, globals and inner shapes. bsame.py comparisons precede claims; each claimed B/context key permits one first load. The final input is 75,417,580 bytes, SHA-256 2d1553bdc177f315f54ae0b35d41ec5988f119f1e5272c2256370999519d00ad. Its first transfer was truncated; the driver failed while extracting, before guest startup and before any load. Chunked retransmission verifies the whole archive and retains the original first-load reservations.

No P, kernel, checker, benchmark entry or performance setting changed. No performance run occurred. Raw B, input archives and full logs remain under /workspaces/kprog-raw/copyhelper/round5. checker-evidence.tar.gz contains the recorded register/branch windows, contexts and new load logs. runtime-state.json names any unfinished jobs.

Current candidate observations: {'refused': 11, 'claimed-for-first-load': 17, 'pending-first-load': 2}
