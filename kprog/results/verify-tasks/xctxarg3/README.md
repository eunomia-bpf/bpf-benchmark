# Guarded context PHI candidate, 2026-12-03

Candidate 70e446504bc1d5df2c0db0182bf9262c3a47d42f adds 70 production lines and removes one in kprog/x86/packet_bounds_ir.cpp. It follows design.md's faithful-interpreter requirement by tracing paired pointer/tag PHIs under an existing tag-one guard and constant pointer-width address arithmetic, then emitting an access from the original context with the proven displacement. The native guard remains. Three compiler boundary checks resolved a context-only guarded edge and retained mixed-pointer and unequal-displacement cases.

New B was generated once for each of six requests and loaded once per request with kprog/verify commit c6db3ef927932077af2c9cbe7b9507c483d222f9, a 3-GiB x86 guest and two load workers. Generation used the task worktree and its own packet-bounds binary. No verification-tool code changed.

| Named subset | Before accepted/refused | Candidate accepted/refused |
| --- | --- | --- |
| Tracee modified-context six | 0/6 | 0/6 |
| Other Tracee eight | 0/8 | not loaded |
| Cilium five | 0/5 | not loaded |
| OTel one | 0/1 | not loaded |

The six requests are post-9f2nfr, post-OiT9nK, post-Vbr8q6, post-WzkiRt, post-j33r6k and post-zfqTcT. Each before log records B1546, context displacement 40, processed 2749, stack 120. Each new log records B10431, context displacement 32, processed 2812, stack 120. programs.tsv names each request, its verdict and the B hash. These are named-subset counts; application census totals remain the coordinator's record.

For post-9f2nfr the candidate IR expresses the earlier read as `*(u64 *)(ctx + 40)`. The new checker trace reaches direct context reads including B1600, `r1 = *(u64 *)(r9 +112)`, with R9=ctx(). At B1605 w6 becomes zero; B10417 adds 32 to R8=ctx(), B10419 copies that modified context to R1, and B10431 reads `*(u64 *)(r1 +0)` with R6=0. The checker refuses that modified context read. post-9f2nfr-refusal.txt retains the surrounding register and branch state. No P-side defect was established.

The gain condition was not met. The worktree was dropped after the six-load step; no production change landed. Its committed patch is saved in /workspaces/kprog-raw/worktrees-saved/kprog-xctxarg3-20261203T085113Z/ and /workspaces/kprog-raw/xctxarg3/candidate.patch. Raw generation, guest logs, B objects and boundary-check inputs remain under /workspaces/kprog-raw/xctxarg3/.
