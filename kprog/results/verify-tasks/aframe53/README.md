# arm64 bounded-fill caller-state continuation

The active request is Tracee post-TNNfTY, vfs_writev_magic_return. Acceptance is 0/1 before and 0/1 after. Tetragon has zero active requests, zero generations and zero loads. Earlier accepted requests retain their recorded verdicts.

Candidate 2f7f8fb415 captures the destination, length and byte before applying the native helper clobbers. It passed 289,344 exact fill comparisons with argument reads checked before clobbers. Generation completed successfully. bsame.py found its B identical to B at 852b879841, so the shared verdict index retained the refusal and no load occurred.

Candidate 4185da48f1 retains numeric tail and bulk iteration in a single local fill subprogram. It passed the same 289,344 differential cases. Generation completed successfully. bsame.py found different executable B; the shared index granted its claim, the Spark1 stock checker loaded it once, and the refusal was durably added to the index. The checker stopped at B65405, a signed comparison following the numeric iterator value load, with 16,777,217 processed instructions and stack depth 480+16 B. The previous B at 852b879841 keeps its refusal at B14922 with a 488 B frame. No native P semantic refusal was established.

The verification source is the retained kprog/verify implementation from 42fcceacadeccb063f960d8a1beeaca6b036c403; generation used the task worktree at each candidate commit. The verify-b binary is /workspaces/kprog-raw/aframe22/aframe26/retained-verify-b29, SHA-256 9e2a2f824b3663bab7ceb995fb6ee0817862ff8cc9a4e8172a2d8ecb537d044e. Native P, the checker, the kernel and timing settings have zero changes. No timing run occurred.

The two new candidate commits add 9 lines and delete 3 lines across the production header and its verification-only path-opening records; no test file was changed. The preceding six saved commits were restored before the two new candidates. commits.txt lists the complete chain. All candidates remain unlanded because acceptance gain is zero. The worktree workflow saved them to /workspaces/kprog-raw/worktrees-saved/kprog-aframe53-20261205T053138Z and removed the task worktree.

Raw products, B objects and logs remain at /workspaces/kprog-raw/aframe53/. evidence.tar.gz preserves request/context metadata, manifests, the differential driver and results, generation metadata and the checker result archive. The Spark1 driver exited with status zero and its dedicated guest stopped. No generation or load remains running. See result.md for the exact next step.
