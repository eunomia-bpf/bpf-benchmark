Candidate: 3bceb6ada3e87ccdd03b85333ccf493f74c8a31c, unlanded. Receipt counts: Tetragon 0/14 accepted before and after. Worktree: /var/tmp/kprog-worktrees/kprog-xtetlimit13; created around 18:34Z, TTL at most three hours.

Pipeline PID 109905, output /workspaces/kprog-raw/xtetlimit13/pipeline.log; expected finish around 2026-12-05T18:58Z (estimate). Process snapshot:
    PID    PPID STAT     ELAPSED COMMAND
 109905       1 Ss         00:55 bash /workspaces/kprog-raw/xtetlimit13/pipeline.sh
 109910  109905 S          00:55  \_ bash /workspaces/kprog-raw/xtetlimit13/generate.sh


Exact next step: read /workspaces/kprog-raw/xtetlimit13/{pipeline.exit,gen.exit,comparison.txt,frames.json,claim.json,verdict.json} once available. Do not start another generation or load while this pipeline owns the job. A same B reuses its verdict; claim exit 0 is retained, 1 reserved, 2 error, 3 busy. The driver only loads a different, newly reserved B once and records it with vindex add.

If accepted, land with bash /workspaces/.agent-state/kprog-lanes/coordinator/wt.sh land xtetlimit13, then commit the landed hashes and 14-request gain. If refused, summarize the new log with coordinator/tools/vlog.py, preserve its indexed verdict, and start from the first refusing instruction. For a scalar key again, use measured-cause.json and instruction-evidence.txt here, and xtetlimit12/measured-cause.json: P 0x1d30's indexed store can erase slot 27 holding the key pointer at stack offset 216 when loop interval information is lost. Source: kprog/formal/c/VerifierLoopShaping.h (small fill and call loop) and kprog/x86/x86_sim_local_bpf.h (CMP and stack tag erasure). The failed ordered CMP candidate remains independently recorded at 6f3e980db2.

If the worktree expires, candidate.patch and commit 3bceb6ada3e87ccdd03b85333ccf493f74c8a31c preserve the candidate on the PVC. Do not reload retained B. Pending boundary: the new B has no result yet. No timing run occurred.

Evidence-path correction: 4b1d5b57208cf3dbcf4027c3a6d5f8fd546b5ad9 points the freeze opening at xtetlimit10/README.md. Generation source remains 3bceb6ada3; this later commit changes only the evidence path. candidate.patch retains both commits.
