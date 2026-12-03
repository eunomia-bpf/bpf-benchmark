# acensus23 handoff

Snapshot 2026-12-03T22:28:48.764453+00:00. Receipt: kprog/results/verify-census-arm64/20261203T200633Z.

All 325 requests with P retain a verdict. Accepted 196 -> 200/325; refused 125. Baseline: 148/325; 52 gains, 0 losses. Refresh: 74 verdict reuses, 57 load records, 3 remaining.

Production changes: none. Receipt commits already pushed: a89e4e7f2ec4d46fd3023c2ab23db95dac3b203a; 8128f4208019da6f680bb324e2c3c6cb1c418e5e. This handoff is included in the next receipt commit.

Per-application accepted before -> after:
- bcc: 23 -> 23/23
- cilium: 26 -> 26/27
- katran: 1 -> 1/1
- otel: 6 -> 6/6
- tetragon: 66 -> 66/114
- tracee: 74 -> 78/154

Remaining refreshes:
- post-djjiwy: generation-error
- post-1P8iCQ: generation-error
- post-j41zMw: pending-generation

Exact next step: preserve the running jobs, collect their remaining result archives, then run raw acensus23/audit.py and report.py through bws.sh. Read refresh.tsv, comparisons.json, jobs.json and continue.log first. Commit the receipt files using csub/commit.sh with each named file, not the directory argument. The driver compares each completed B against retained results and other task generations, then checks the canonical B and loader context across all 325 requests before dispatch. Same B keep verdicts. Each changed B is loaded once except the recorded initial cross-request repeat.

Running processes (Workspace): generation shell 2832581, generation supervisor 2832585, generation inputs and output /workspaces/kprog-raw/acensus2/acensus22/requests.tsv and gen/; driver 2924300; retry watcher 2923399; transfer server 2894304 on port 19273. Own process records are raw acensus23/{continue,retry,server}.pid. Active children of 2832585 finish the remaining named generation requests. Main completion writes raw acensus22/generate.rc.

Running Spark workers, verified live at handoff: spark1 PID 1153643, spark2 PID 1028622; both use /home/yunwei37/kprog-verify/acensus2/acensus23/load.py and their worker.log. They remain available for pending batches. No load batch was outstanding at the last collection. The driver writes schedule.done after retry.done; each worker drains its assigned jobs before exiting.

The retry watcher waits for main generation, moves the two failed initial generation directories into raw acensus23/failed-generation/, and retries errors serially into the existing acensus22/gen/. It records retry-generation.pid, retry-generation.log, retry.rc and retry.done. The initial errors were LLVM frontend out-of-memory under the earlier address-space cap; generation-errors.tar.gz keeps those logs. The cap is absent from the inherited current generator. No failed-generation B was loaded.

Estimated finish: remaining main generation by 2026-12-03 22:55 UTC; serial retries and remaining loads by 2026-12-03 23:20 UTC. These are estimates from observed progress. The receipt remains a mixed-source census with every retained/new B source commit and interval recorded.

Blockers: refresh generation/retry is still running. All retained-B association holds were resolved. One repeated cross-request load occurred in initial batch acensus23-000: post-5sOQk2 equals retained post-BvRFVA in canonical B and loader context. Both records remain preserved. cross-load-audit.json records it; later dispatch uses the full index. No accepted-to-refused baseline transition needs a bisect or a new problem task.

Raw and evidence start points: /workspaces/kprog-raw/acensus2/acensus23/; /workspaces/kprog-raw/acensus2/acensus22/gen/; receipt verdicts.tsv, refresh.tsv, audit.json, cross-load-audit.json and evidence.tar.gz. Production and timing sources were unchanged.
