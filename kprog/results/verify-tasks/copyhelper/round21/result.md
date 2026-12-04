# Comparison-entry arm64 counted regions

Production candidates: b824e21140 (comparison entry and 64-bit counters), 0296c3513a (disjoint regions), 2325ef3928 (unit induction through a temporary). The candidate changes total 37 net production lines. Landing outcome: No acceptance gain; production candidate archived and worktree dropped..

Seven B generations completed at pinned source commits. Five changed B received one first load each on Spark1, using the shared verdict-index claim/add protocol. The identical post-HH7346 B and the final identical post-H1lcV9 B reused retained refusals without loads. No accepted request was regenerated or loaded. attempts.json records every source commit, comparison, B, context and verdict. The candidate22 transfer initially packaged the preceding verdict directory; no candidate22 verdict was indexed from that archive. Its actual first-load logs were then collected from verdicts2 and indexed without another load.

The existing 25,431 byte-copy semantic cases passed. Focused region cases passed for 32/64-bit counters, pre-test ordering, the final equality test, native instruction coverage, temporary induction, and rejection of missing initialization or nonunit increments. The candidate recognizes three disjoint regions in post-BGQq50 and two in post-H1lcV9.

Counts from the latest task receipt, before -> after:
- arm64/tracee: 12/31 -> 12/31
- arm64/tetragon: 0/2 -> 0/2
- x86/tracee: 7/8 -> 7/8
- x86/tetragon: 0/2 -> 0/2

post-H1lcV9: BPF program is too large. Processed 16777217 insn at B16209; processed 16777217, stack 216.
post-BGQq50: BPF program is too large. Processed 16777217 insn at B43586; processed 16777217, stack 424.
post-HH7346: R3 !read_ok at B376; processed 1006119, stack 376.

Next step: continue the remaining compiler-lowering refusals from refusal-evidence.json and programs.tsv. Start from the latest changed B and its numbered refusing instruction, then map that instruction to native control flow. The saved production candidate is /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper21-20261204T131211Z. For post-HH7346, trace the auxiliary cell for logical stack word 15 across the 0x11c recovered read, the 0x120 branch and the 0x124 32-bit stack read; B287 clears caller-saved registers, and B292 reaches B376 before R3 is defined. The word also has later 64-bit native reads. This receipt establishes a lowering refusal, not a P-side semantic defect.

Raw products and logs: /workspaces/kprog-raw/copyhelper21/. No generation or load process remains. Verification-tool commit: 508fd438b146880fc4b7de0b44b8087745cb7257. Guest identity: /workspaces/kprog-raw/copyhelper21/candidate23-guest-identity.txt. No infrastructure blocker remains.
