# X86 census continuation

The predecessor phases and four terminated PIDs are recorded in predecessor-state.txt. The current census uses the current per-request generation lock, four workers on CPUs 8-19, and four stock-verifier guests with two concurrent loads each. Each generated input records its source revision. The raw run is /workspaces/kprog-raw/verify-fix-scalar24-20261202/.

The baseline from vfsmall17/rotate accepts OTel 7/14, Tracee 17/167, Tetragon 18/117, BCC 21/25, Cilium 33/64, and Katran 0/1: 96/388 in total. At the dependency snapshot in dependency-state.txt, the census has generated zero programs. Current acceptance counts await these first loads.

The exclusive generator lock belongs to armfix4's existing window, PID 347313, in its 98-program application generation. The current census and the earlier announced writers wait for this owner. Its process and lock evidence are retained in dependency-state.txt.

census.sh is running as the PID recorded in the raw directory's census.pid. continue.sh is running as continuation.pid. It packages and commits the census after all programs finish, then checks the prepared probe-read length candidate if perf_go_labels remains refused, followed by the backend frame candidate if event_execve remains a generation error. Each candidate window checks only affected programs and commits before its application and remaining-program checks.

The auxiliary read-set candidate from the predecessor is already committed as 5703027559. The census supplies perf_unwind_hotspot's first verdict for that change in this task. Any remaining acceptance loss needs a separate fix-forward window after the census. The source tree has no uncommitted production change from this task.
