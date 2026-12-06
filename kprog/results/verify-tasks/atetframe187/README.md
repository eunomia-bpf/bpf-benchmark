# Paired stack-restore capture recovery

Request post-JJoagQ (Tetragon) at saved source 8fbcedb05c57564f4429ced59f1fa094930704cd remains refused at B116558 / P0x1918 after 16,777,217 processed instructions, frame 416 bytes. The retained verdict was summarized with vlog.py; its verification source is c65d03ba6587a59916d4e33853e8757c12664b10. The previous diagnostic used the same retained B once on spark1. This task performs zero generation, zero indexed loads, and zero diagnostic loads.

Scoped acceptance counts: Tetragon 0/1 before and 0/1 after; BCC, Cilium, Katran, OTel and Tracee each 0/0 before and after. Application totals belong to the coordinator census.

The lab reboot ended the previous upload endpoint. Relay request atetframe187-1.sh recovers only the existing Spark archive from /home/yunwei37/kprog-verify/atetframe186. The workspace endpoint is 10.42.1.20:48601. Existing zero-length upload evidence under atetframe186 is preserved. The restored task worktree was saved and dropped without a production commit at /workspaces/kprog-raw/worktrees-saved/kprog-atetframe187-20261206T154158Z.

Pending: existing Spark archive transfer through relay request atetframe187-1.sh. Workspace jobs: {'server': '25754', 'collector': '29443'}. Expected transfer and analysis finish within two minutes after the relay executes that request; relay execution time is not yet known. Spark predecessor worker PID 1976778 and path are retained as historical identifiers; this task has not observed its current status.

Exact next step: inspect spark-relay/res/atetframe187-1.out and .rc, then /workspaces/kprog-raw/atetframe187/finalizer.done, collector-error.txt and analysis-summary.json. The collector validates a nonempty archive, analyzes it and commits a completion receipt. If transfer fails, recover the existing Spark archive with a new relay request and no new capture. Once analysis is available, restore 8fbcedb05c in a fresh task worktree and implement the measured paired-restore reduction, then generate, bsame-compare, claim, load a changed reserved B once and land on gain.

Dependency: the existing diagnostic archive is reachable only through the Spark relay; its response is pending. No source change can be selected from unobserved state classes.
