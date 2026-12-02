# PUSH stack-value enumeration, 2026-12-02

`push.sh` adapts the retained vfscalar6 trial to the per-request generation lock: it creates `generator.want`, takes the exclusive lock, removes the marker after acquisition, and sets `GEN_LOCK_HELD=1` for generation inside that window. It rebuilds the single packet-bounds binary before applying the PUSH hunk. Two generation workers run the all-request phase on CPUs 8-15. The shell syntax check passed. Procedure commit: 581c84d636153d66a40045a24f60543d2d8109b2.

The job started at 10:06Z and waited in `flock -x`. `lock-evidence.txt` records PID 61162 (`run-rest-vfmin4.sh`) holding the shared lock across its batch, with generation child PID 61190 in state T. Both inherited file descriptor 9 for the generator lock. The per-request change in `kprog/verify/gen.py` does not release the outer script's lock. The stopped process and its parent were preserved. This task's waiting PIDs 85053 and 85058 were terminated, and its `generator.want` marker was removed.

The job reached neither the packet-bounds build nor the generator edit. `generator-diff.txt` is the empty generator diff after cleanup. No new B or stock-verifier verdict was produced. `counts.tsv` retains the predecessor's 388-request accepted counts: OTel 6/14, Tracee 17/167, Tetragon 17/117, BCC 20/25, Cilium 33/64, Katran 0/1, total 93/388. After counts remain unmeasured.

Next: the owner of the stopped vfmin4 batch releases its inherited shared-lock descriptors, then run `bash kprog/results/verify-fix-20261202/vfscalar7/push.sh`. It checks post-0s9h2j and post-9QcPeN first. If both are accepted, it generates and checks all 388 requests, compares the accepted set, and commits or removes the PUSH hunk before the exclusive-lock job exits.
