# Tracee context-spill reconstruction

Named scope: x86 Tracee post-3EJcuD. Acceptance before 0/1; after 0/1. Application-wide totals remain with the coordinator census. Production changes landed: 0.

Candidates in the task worktree:
- f3bc92ad05 restores saved candidate 993440e11f: dead spill-byte normalization at loop joins.
- ecfd38c48c preserves fixed stack alternatives at their first backedge join, handles complete 32-bit register overwrites, reconstructs proven context spills, and selects storage using separately rounded frames.
- 558638fe48 restricts reconstruction to cells completely inside the active source stack frame.

Source proof: RSP is -216 at P0x465, P0x702, P0xdb1 and P0x441e. Both stores write RBX = EntryPointer(0) to stack cell -56. The previous analysis loses this identity at writes P0xdc1, P0x4270, P0x427e and P0x4285. Corrected analysis preserves EntryPointer(0) at P0x441e and records zero such invalidations. Reaching-definition and alias evidence is retained beside this receipt.

One B at ecfd38c48c was generated, compared with cptracee12 using bsame.py (different), reserved with vindex claim exit 1, loaded once and added as refused. Verification source: ecfd38c48cb2794400cc28af6f49dc295684880a. The stock checker reports B127453, R1 max value outside the allowed memory range, processed 3,990,324 instructions, frames 456+16 B. Rounded frames are 480+32 = 512 B. The earlier refusal at 993440e11f remains recorded with its B.

B127453 maps to P0x46a6, the byte store in the string-copy loop P0x4694-P0x46b0. The recorded map is bufs, size 32768. Its base offset interval reaches 16383 and the current index is 16385; their sum reaches 32768 for a one-byte store. The next investigation is the source RCX/RDX copy bound and its lowering. No semantic classification of this source path has been made.

Seven focused checks passed: disjoint stores preserve identity, overlapping stores remove it, eax overwrites remove old pointer uncertainty, ax partial writes retain uncertainty, fixed loop alternatives converge, active cells reconstruct, and released cells retain the interpreter load. Syntax compilation and diff checks passed. Candidate production delta from 33bcab0f27: +612/-9 lines; freeze ledger: +6 lines. Most production growth (+594/-6) restores the saved shaping candidate.

The final active-frame candidate 558638fe48 completed generation successfully. bsame.py reports the same executable B digest bbc0ac1551a294da0433d5eb1a1e2ace73007011d48433358a6dd28777689339 as the indexed ecfd38c48c refusal. The retained refusal is reused with zero further loads.

Continuation evidence: P0x412b masks R8D to 0xfff; the direct edge P0x413a to P0x4673 preserves R8. P0x4673 tests its low word for zero and P0x468e forms count minus one. Thus this source copy loop has request <=4095, bound <=4094, and byte-store index <=4093. With destination offset <=16383, the source copy-store offset is <=20476. The recorded checker index 16385 exceeds this source interval. The lowering point that loses the interval has not been established; the source path has not been classified as a genuine semantic refusal. continuation-evidence.json retains the native instruction evidence.

The worktree was dropped and its candidates saved under /workspaces/kprog-raw/worktrees-saved/kprog-cptracee14-20261205T194549Z. No production changes landed. No background generation or load remains. Task compiler intermediates were removed after evidence extraction; retained objects, check logs, verdict index records and candidate patches remain on the PVC.
