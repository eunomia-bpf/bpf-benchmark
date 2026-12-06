495df45c23 Read compact arm64 tag pairs as complete scalar cells: candidate collected; both named objects refused, no production landing.
Tetragon post-BZEDvA: 0/1 -> 0/1 retained; candidate frame 656 -> 648 B; refused B348, processed 589, write -584; P0x4c ldur w23,[x22,#63].
Tracee post-TNNfTY: 1/1 -> 1/1 retained; candidate frame 372 -> 368 B; refused B4676, processed 1794, scalar-zero byte-load address; P0x3bc after P0x3b4 restore [sp,#96].
BCC/Cilium/Katran/OTel each 0/0 -> 0/0. Original master Tracee acceptance retained. Two differing objects first-loaded in predecessor pipeline; collected and indexed here; zero additional loads.
Tracee evidence: variable-shift membership B4628..4630 follows raw scalar read B4994; normalization B4637..4642 broadens the tag to 0..15; B4644..4645 reaches tag4 and R3=0.
Tetragon evidence: 176 B default objects + 472 B spill slots = 648 B.
Verify source c65d03ba6587a59916d4e33853e8757c12664b10; generated source 495df45c234c69a6804a1d0664f36e8d4c354aa0.
Saved/dropped atetframe139 at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe139-20261206T090519Z. Fresh atetframe147 current-source worktree has no production edits and is dropped after diagnosis.
Exact next: preserve tag membership and scalar normalization with interval-preserving ordinary comparisons; test all byte tags; reduce the measured Tetragon spill live ranges; then generate, compare, claim and first-load only changed named objects. Land only on named gain plus changed Tracee acceptance.
No running task jobs or external blocker. The measured frame and tag intervals remain the compiler blockers.
Receipt: kprog/results/verify-tasks/atetframe147/README.md.

Current-source diagnostic worktree saved at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe147-20261206T090810Z.
