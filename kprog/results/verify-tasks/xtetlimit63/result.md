Production commits: none. Receipt commit: supplied in the final handoff.
Tetragon named shared-B group: accepted 0/14 -> 0/14; refused 14/14 -> 14/14.
Retained B at 3c17c36b19: refused; processed 16,777,217; B30518/P0x1f31; frame 504 B rounded 512 B.
Four stores: P0x1d30 writes Boolean u32 values at rsp+64/68/72/76, index 0/4/8/12, source process_filter_pid; initial cells also 0 or 1.
All later reads before overwrite: P0x2137/P0x213b/P0x213f/P0x2143; then AND or OR and zero-test. Native byte-lifetime trace covers 658 states; res does not escape.
At B33214, 652 full-state samples per fp-96/fp-104 cache word have allowed bits contained in 0x100000001: both u32 lanes retain [0,1]. Final-read B ranges have zero visits in the retained capture.
P0x1f31 loads enter->key.pid or enter->nspid, independently of those cells; source allows full u32. No bound-narrowing production change is justified by this trace.
Saved and removed worktree: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit63-20261206T040345Z. Seven restored production-source files matched xtetlimit59 hashes; zero new production delta.
This task: zero generation, zero bsame comparisons, zero ordinary loads, zero new captures, zero index updates. No background jobs or PIDs remain.
Exact next step: close the missing-Boolean-bound hypothesis for this lifetime. Quantify source-equivalent branch/metadata alternatives in the retained capture on P0x1d34 -> P0x1d41-P0x1f31 and helper-return paths. Demonstrate a duplicate representation or lost source fact before selecting a lowering change. Keep native P and rounded frame <=512 B; only then generate, bsame, claim and first-load a changed unrecorded B.
Blocker to production/landing: the traced cells already retain the source Boolean bound in sampled states; the final-read interval is absent from this capture, and no avoidable lowering defect is established.
