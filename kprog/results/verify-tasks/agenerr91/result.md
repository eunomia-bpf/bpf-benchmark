Candidate 28409f085e355598bc7c6acd89a6fb8deebc4713 — Lower bounded arm64 fills as full words and exact byte tails (saved, not landed).
Tracee named cohort 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
Generation status 1 at 242.2 seconds: a memset call the BPF backend rejects at arm64_sim_local_bpf.h:1436:41, the byte-tail store for native fill P+0x3220.
No new B, bsame comparison, index claim or load; no candidate verifier/frame/processed result.
Retained B at 2d172060ec: refused at B23631, processed 16777217, frame 288 bytes; its verdict stays indexed.
Saved/dropped predecessor worktree at /workspaces/kprog-raw/worktrees-saved/kprog-agenerr90-20261206T031603Z.
Local server 386037 and Spark1 worker 1823634 stopped after command checks; no pending jobs.
Next: Restore saved candidate 28409f085e355598bc7c6acd89a6fb8deebc4713 in a fresh task worktree; lower the memset call the BPF backend rejects, formed at the exact 0-to-7-byte tail store (arm64_sim_local_bpf.h:1436) while preserving the native fill prefix and byte values. Generate only post-xKDiTz; once B exists, compare it with the retained B using bsame.py, claim and load only a changed unindexed B once, then index and land on the named gain or save/drop with the measured result.
Blocker: backend memset diagnostic prevents B generation.
