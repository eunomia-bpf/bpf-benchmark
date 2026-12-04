# Physical-entry typing and inherited candidate closeout

Production commits: none. The four Tracee socket-argument requests retain
those same-byte candidate refusals: post-Kz5ys3 and post-v5OkZx at B67,
post-Xpuai5 and post-l4q9XW at B106. This continuation generated and loaded
zero B. Their existing indexed observations remain unchanged.

The retained x86 and arm64 layouts place scalar fields in physical skb
bytes 168..175, while the socket field is at 24. The public __sk_buff ABI
places sk at 168. P uses the physical entry with the public offsets.
An integer predicate on the word at 88 does not itself establish pointer
provenance for bytes 168..175. The retained source model establishes no
complete entry-domain invariant. A same-byte socket typing transformation
has no established soundness proof, so this step records that blocker.
Start the next proof from pside11-analysis.md, pside11-entry-source-evidence.txt,
pside8-layouts.json, pside8-instruction-evidence.txt and
/workspaces/kprog-raw/pside12/source-model.json. Determine the physical-entry
guard invariant across the admitted attachment domain before proposing a
representation change. Preserve the source reads and helper contract.

The inherited pside12 patch changes recovered indexed map reads, a separate
inventory problem. Its base is 8ab38ac881d4dbc0ed6fdf2397c387558828379d;
the exact uncommitted delta is pside14-candidate.patch. Generation completed
five B. The recorded bsame comparisons show two changed Tetragon B and
three unchanged controls. pside13 loaded the two changed B once each:
post-13aOPX refused at B31872 after 1064784 instructions, stack 464;
post-zoQSF2 refused at B10865 after 691551 instructions, stack 344.
pside14 associated these completed loads with their existing claims through
vindex add. Neither candidate gained acceptance. The controls retain their
same-B observations and received no new load. Verification-tool source:
508fd438b146880fc4b7de0b44b8087745cb7257. Each context preserves the binary hash.

The candidate worktree was dropped with its patch preserved at
/workspaces/kprog-raw/worktrees-saved/kprog-pside12-20261204T061707Z/.
pside14-evidence.json and pside14-evidence.tar.gz preserve comparisons,
claims, contexts, source model, both completed logs, index additions and
the worktree closeout. Raw evidence stays in /workspaces/kprog-raw/pside13/.

pside14-inventory.tsv gives all 62 rows a reported-check class and names its
evidence basis. The three landed-source acceptances remain accepted; 59
whole-P proof obligations remain unresolved, including the four socket
requests. A reported-check class is not a native semantic counterexample.
For the two indexed-map requests, the next step starts with the saved patch,
the candidate first messages and the original recovered-read instruction
evidence; establish the remaining ordinary pointer typing facts in a new
single-problem worktree. Other rows retain their per-request next_step.

Retained physical-entry cohort accepted/total, before -> after:
x86 Tetragon 0/17 -> 0/17, Tracee 0/15 -> 0/15, Cilium 3/8 -> 3/8,
OTel 0/1 -> 0/1; arm64 Tetragon 0/15 -> 0/15, Tracee 0/6 -> 0/6.
Total 3/62 -> 3/62. These counts describe the retained task cohort;
this continuation performed no master census or performance run.

No background job was started in this continuation. The inherited load
completed with load.rc=0. No candidate worktree remains. Pending-job PIDs
and expected finish times: none.
