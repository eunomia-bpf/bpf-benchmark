Candidate source e423aa906b (chain cdf9f34076, 2127aa1446, e423aa906b); drop completed.
Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
post-xKDiTz verdict: refused; mode one-changed-B-load.
Before: 58 captured B20287 entry records/classes at 346e03caa9. Projecting away fp-120/fp-144/fp-152 gives 43 classes. The changed B has no after-entry capture; 43 is a projection, not an observed count.
Native auxiliary liveness at P0x346c keeps slots 3,4,5,26; all 32 other tags are normalized before composed byte-copy emission. Architectural bytes and live values/tags are preserved. The independent packed-tag model passed 307200 updates across 512 capacities; actual BPF operations compiled. Source emission check passed at the named entry.
Evidence and all raw logs: /workspaces/kprog-raw/agenerr111/. Verification source: e423aa906b3ce2c2d47af569f6e58f40fd72100b.
Next: If the new B is at the processing limit, capture its entry states once and map the current entry to P0x346c. Normalize dead saved representatives only after mapping every shared cell lifetime; generate, compare and claim a changed B before its first load.
Blockers: none. Background jobs: none after pipeline completion.

The first two generation attempts were interrupted before any claim or load while adapting the normalization placement to current master. generation-interrupted.txt records both attempts. All old verdicts remain attached to their B and source commit.
