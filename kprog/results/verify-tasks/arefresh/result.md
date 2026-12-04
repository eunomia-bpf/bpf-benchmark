# Refresh continuation

Pinned generation source: 06578a7a1207397185d43eee80da6017b4dc69fd. Verification source: 508fd438b146880fc4b7de0b44b8087745cb7257.

Snapshot 2026-12-04T13:42:22.220439+00:00: 15/48 scoped requests have a recorded generation or checker outcome: {'refused': 7, 'generation-error': 8}. programs.tsv and first-refusal-groups.tsv preserve each outcome. Ten accepted requests retained their records with zero generation and zero loads. No production changes.

Background work continues. Generation shell PID 4136323, generation Python PID 4136327, comparison/collection driver PID 4136324, transfer server PID 4136325, finalizer PID 4156982. Spark1 worker PID 1371941; Spark2 worker PID 1210157. Expected finish 2026-12-04 14:45-15:15 UTC, estimated from observed generation progress. The worktree /var/tmp/kprog-worktrees/kprog-arefresh is still required by generation. Its original creation was around 13:16 UTC; wt.sh enforces its 3-hour lifetime.

Exact next step: inspect /workspaces/kprog-raw/arefresh/driver.log, generate.log, records.json and jobs.json. Leave the existing generation and loading processes running. The finalizer /workspaces/kprog-raw/arefresh/finalize.py waits for driver.done, runs report.py, drops arefresh through wt.sh, copies the final receipt, commits/pushes it through csub/commit.sh, and writes finalize.done with the resulting commit. The committed snapshot precedes the finalizer so progress is reviewable while work continues. The active worktree is retained until generation ends.

If finalize.done is present, read it and the updated README.md, programs.tsv, counts.tsv and result.md. If a process exits early, inspect its existing log and claims; resume the existing queue without regenerating completed requests or reloading retained B. All scripts and raw data are under /workspaces/kprog-raw/arefresh/.

Known blocker: llc-18 exits 1 while parsing ordered MIR with a duplicate local value definition. Start a follow-up compiler task from kprog/verifier_shaping.py frame_allocation, the affected gen/<request>/generation.log and gen.json files, and the saved generation logs in evidence.tar.gz. The current refresh keeps its fixed source and records generation errors separately from checker refusals.
