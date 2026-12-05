Completed step: measured both generated pilots, compared each with retained B, recorded frame-limit decisions, and retained slot-pressure evidence. Tracee post-MtIuQx: 640 B; Tetragon post-6yvtCV: 728 B. Named-pilot accepted counts: Tracee 0/1 -> 0/1; Tetragon 0/1 -> 0/1. Zero loads. No production landing.

Candidate commit 217692fee6f9ac2003cf83d47d5d80a1466d34c9 is saved under /workspaces/kprog-raw/worktrees-saved/kprog-xframe48-20261205T091409Z/; wt.sh drop xframe48 removed its worktree.

Exact next step: start a new task worktree at current master and inspect the saved candidate patch plus kprog/results/verify-tasks/xframe49/pressure.py and the two *-pressure.json files. In kprog/verifier_shaping.py, start at split_frame_webs and reuse_frame_storage. Investigate byte-range reads/writes and the 39/59 entry-live cells at the recorded peaks before selecting a faithful lifetime/storage change. The whole-cell peaks are 612 B (Tracee, block 64101 exit) and 720 B (Tetragon, block 452748 operation 110). Selected B and generator provenance remain in /workspaces/kprog-raw/xframe48/gen/. Rebuildable MIR intermediates were removed; generation of any future candidate uses its new worktree and only still-unaccepted requests.

Blocker: both selected frames exceed 512 B. No background generation, load or analysis remains running. No guest was launched in this session.
