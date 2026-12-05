Completed generation, comparison, claims and first-verdict collection for all seven named requests. Tracee accepted/refused: historical 0/7; current-master 0/7; candidate e081171d41 0/7. {'one-changed-B-load': 6, 'retained-index': 1}. No acceptance gain. Candidate is saved through wt.sh drop asubptr1; production change is not landed.

Start with kprog/verifier_shaping.py:frame_allocation and reuse_frame_storage. The six return requests first decline at B394, P 0x194 ldrb w8,[x27,#4]; post-zxouP5 first declines at B184, P 0x90 stp xzr,xzr,[x20,#32]. All emit a stack store at fp-520. Preserve P while correcting the frame lowering, then generate only these still-refused requests; compare with bsame.py and claim/load each changed B once. Resume the zero-test candidate only after the earlier frame refusal is cleared.

Evidence: programs.tsv, post-*-evidence.json, post-*-stack.json. Raw records: /workspaces/kprog-raw/asubptr1c/records.json and results/. Generation and load workers have completed. Candidate HTTP server PID 79728 is stopped during closeout; predecessor HTTP server PID 57173 is retained.

Candidate patch saved at /workspaces/kprog-raw/worktrees-saved/kprog-asubptr1-20261205T061027Z/0001-Preserve-materialized-arm64-register-values-in-zero-.patch. Worktree removed after collecting all candidate verdicts.
