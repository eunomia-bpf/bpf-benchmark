# atetframe9 constant-preserving paired provenance

Completed the frame-cause alternative for the sixteen named arm64 Tetragon requests. Tetragon accepted 0/16 before and 0/16 after; earlier refusal records remain with their B. The accepted Tracee request in aregen remains accepted (1/1) and was outside generation. Zero checker loads and zero claims.

| Candidate | post-JJoagQ frame | post-BZEDvA frame |
| --- | ---: | ---: |
| Retained 63fa188a2d / saved a77a4b697d state | 640 B | 640 B |
| 45c9665cd5: preserve wholly constant pairs | 848 B | 856 B |
| 15a3f5589e: also preserve individually constant tags | 848 B | 856 B |

Each candidate generated both representatives successfully. Both compare different from the retained 640 B objects through bsame.py; the two candidates compare same to one another for each representative. Neither fits 512 B. Other fourteen named requests retain their prior records without generation or loading. Full-byte packing round trips retained all 65536 tag pairs.

Both commits include the saved range, helper-position, and release-position prerequisites on base eae418c934. Final candidate delta is +69/-13 production lines plus three freeze rows; no test code was added. The design sentence followed is validation step 2: specialize the faithful interpreter to P, compile B, and submit it to the stock checker. Source byte accesses and tag-routing semantics keep their existing sequence. No production change landed.

Deepest slot evidence: post-JJoagQ slot 510 is eight bytes at -848, storing a source-stack base plus a derived byte index; B54044 writes it and B54064/B140944/B140997/B141066 read it. Later mapped source use is ldr w9,[x0,#4] at P0x6b4. post-BZEDvA slot 516 is eight bytes at -856, holding a derived source-stack byte address with final +249; B54032 writes it and B54047/B140940/B140992/B141060 read it, including ldr w9,[x0,#4] at P0x704. The compact frame-origins and deepest-values records include machine definitions, source locations and every deepest B access. Full slot inventories remain in raw output.

Generation used this task worktree's kprog/verify, unchanged from eae418c934. generation-records.json retains exact source commits, durations, B paths and hashes. Raw output and analysis: /workspaces/kprog-raw/atetframe9/. Candidate commits and patches: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe9-20261205T064448Z/. The task worktree was removed; no pending job or claim remains.
