495df45c23 Read compact arm64 tag pairs as complete scalar cells (candidate; not landed; 1 production line, 18 test lines added).
193b38c1b8 candidate: both different objects loaded once and indexed refused with verify commit c65d03ba6587a59916d4e33853e8757c12664b10.
Tetragon post-BZEDvA: frame 640 -> 656 B, refused B349, processed 589, stack write offset -608; maps to P0x4c ldur w23,[x22,#63].
Tracee post-TNNfTY: frame 380 -> 372 B, refused B9776, processed 3661, map-value pointer interval; maps to P0x2c64 str x21,[sp,#88]. Its original master B stays accepted.
Named retained counts: Tetragon 0/1 -> 0/1; Tracee 1/1 -> 1/1; BCC/Cilium/Katran/OTel each 0/0 -> 0/0.
Three targeted tests pass; the read-width test verifies optimized LLVM retains complete 64-bit volatile accesses for both tag halves.
Generation pipeline PID 780158 runs in /var/tmp/kprog-worktrees/kprog-atetframe139; expected completion about 09:03-09:06Z. Outputs /workspaces/kprog-raw/atetframe145/generate.{log,rc}; preparation and frame evidence follow automatically, then relay atetframe145-1.sh reserves first loads in a 16 GiB guest.
Exact next: inspect generate.rc, prepare.rc, frame.rc; when atetframe145-001-result.tar.gz exists, run /workspaces/kprog-raw/atetframe145/collect.py and vlog.py. Keep same/indexed verdicts. Land only with named gain plus changed Tracee accepted; otherwise map each refusal, save/drop atetframe139 and continue from measured cause. Worktree deadline about 11:16Z.
No external blocker; next dependency is running generation. Receipt kprog/results/verify-tasks/atetframe145/README.md.
