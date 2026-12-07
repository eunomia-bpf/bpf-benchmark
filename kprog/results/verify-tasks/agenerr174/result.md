agenerr174: guarded interval assembly compilation repaired; candidate generation in progress

Candidate commit (unlanded): 15d6b6141f Compile arm64 guarded interval remainder assembly correctly.
Restored candidate b2e44aa532 and its five prerequisite commits, including guarded remaining-length interval and scoped byte output changes.

The agenerr173 pipeline ended at object assembly: llc-18 rejected unescaped %=, which extended assembly expanded into an assembly instance integer (r7 0 16385). No B or checker verdict was produced by that attempt. The corrected template emits %%=, preserving the proved [0,16384] native interval and subtraction semantics. 14 focused tests pass, including compilation of the actual emitted subtraction into a BPF object.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. B at 336c922b4a retains its processing-limit refusal. No new checker verdict yet.

Running jobs: generation PID 1689252; continuation PID 1689253; transfer server PID 1689251. Raw outputs: /workspaces/kprog-raw/agenerr174/. Expected finish around 15:24 UTC.
The continuation compares with bsame.py, records rounded call-chain frames, claims a changed B once, loads it once on Spark, collects/indexes the verdict, writes vlog.txt, and lands on acceptance or saves/drops on refusal. Its 16 GiB guest runs outside the 6 GiB generation limit. The transfer server discovers the current pod address.

NEXT: read pipeline-state.json, completion-summary.json, static-frame.json and worktree action log once complete. Read vlog.txt, or summarize its single new checker log with vlog.py if absent. On processing-limit refusal, map the last instruction to candidate.c.gz and perform the single diagnostic capture for that B; record processed count and iterator-head varying fields next to the 336c922b4a record. On generation failure, summarize gen.json and its failing command and repair that compilation step. If landing conflicts, restore candidate 15d6b6141f and resolve landing without regenerating or reloading its B. Do not repeat a claim or load. Preserve every indexed verdict.
Blocker: candidate generation and its first verdict are still running; no landed acceptance for the named request.
