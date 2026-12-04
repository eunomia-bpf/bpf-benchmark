from pathlib import Path
import json,datetime
Q=Path('/workspaces/kprog-raw/xframe24');D=Q/'receipt25';snap=json.loads((D/'snapshot.json').read_text());counts=json.loads((D/'counts.json').read_text());decisions=json.loads((D/'decisions.json').read_text());first=sum(x.get('mode')=='first-load' and x.get('generation',{}).get('source_commit')==snap['candidate'] and x.get('generation',{}).get('source_commit_end')==snap['candidate'] for x in decisions);current=(Path('/workspaces/kprog-raw/xframe23/current.tsv').read_text().split('\t')[2])
(D/'README.md').write_text(f'''# X86 auxiliary-frame continuation

Snapshot: {snap['time']}. Production candidate `{snap['candidate']}` remains committed in `/var/tmp/kprog-worktrees/kprog-xframe`. This continuation landed no production change. The candidate changes `kprog/verifier_range_shaping.h` and `kprog/verifier_shaping.py`, +10/-1 lines, following design verification step 2: specialize the faithful interpreter to P and compile B for the standard checker. `candidate.patch` retains the exact change and `candidate-commit.txt` its commit message.

The predecessor's queue contains 60 requests. This continuation prepared the six additional Tracee requests from the task prompt, their baseline first errors and input hashes. `all-requests.tsv` contains all 66 named requests. The six additional inputs are distinct from the original queue and from each other. Their generation has not started.

Recorded landed-source cohort counts remain Tetragon 14 accepted / 36 refused / 1 generation error and Tracee 0 accepted / 15 refused / 0 generation errors, before and after this continuation. Candidate completion is a separate count: {snap['candidate_completed']}/66. `counts.json` and `programs.tsv` distinguish these counts from historical and transitional verdicts. Application-wide counts come from the coordinator census.

Existing first-verdict records remain in `decisions.json`; their source identities and log summaries are retained per request. In particular, post-NJvQpp records a source transition from `38325a1ea1` to the candidate, rather than a generation entirely at the committed candidate. The source witnesses and both generation identities stay with that verdict. The inherited controller completed {first} first load(s) of B generated entirely at the candidate during this continuation. Equivalent B/context results were resolved through read-only index lookup; no repeated load was requested. The completed post-5K7kE9 candidate first-load verdict is refused at B1, FP-696, after 2 processed instructions; its thirteen matching requests reuse the indexed verdict.

The inherited stack-cell tag and invocation-stack host checks passed; their output is retained in `lifetimes24-tests.log`. Verification-source commit is `{snap['verify_commit']}`. The frozen native input and standard checker were unchanged. No performance run occurred.

Raw generation and first-load records remain in `/workspaces/kprog-raw/xframe23/`. This continuation's request preparation and snapshot scripts remain in `/workspaces/kprog-raw/xframe24/`. `result.md` identifies the active jobs, pending work and worktree deadline.
''')
processes=json.loads((D/'processes.json').read_text());ps='\n'.join(f"- {x['file']}: PID {x['pid']}; {x['process']}" for x in processes)
(D/'result.md').write_text(f'''# Next step

Snapshot {snap['time']}. Resume the committed candidate `{snap['candidate']}` in `/var/tmp/kprog-worktrees/kprog-xframe`; use `wt.sh` task name `xframe`. The shared master snapshot is `{snap['shared_master']}`; both production paths have concurrent changes there. Preserve the candidate source identity while its existing generation is active. No candidate acceptance gain has been established. Do not land it on the current incomplete records.

Start with `/workspaces/kprog-raw/xframe23/refresh.log`, `tracee-generation.log`, `load-watch.log`, `accepted24.log`, and `source-witness24/`. The active requests at this snapshot are {current} and post-ZxiWE9. `gen.py` retains source-transition attempts and then generates at the current commit. Keep their source identities separate. The existing controller compares generated B with retained B using bsame and uses shared verdict-index claims for first loads.

The 14 accepted controls are handled by the already-running `accepted24.py`, after `tracee-generation.exit`. Its outputs are `accepted24/decisions/` and `accepted24/summary.json`. The controls are part of the named cohort and must retain acceptance on the candidate before landing.

The six added requests have not entered the running predecessor queue. Their exact source rows are `/workspaces/kprog-raw/xframe24/extra-requests.tsv`; all 66 are in `all-requests.tsv`. Their before-verdicts are in `extra-baseline.json`, from `kprog/results/verify-tasks/xframetr/frame-causes.tsv`. After a generation slot becomes available, start in the task worktree with `taskset -c 8-19 python3 kprog/verify/gen.py /workspaces/kprog-raw/xframe24/extra-requests.tsv /workspaces/kprog-raw/xframe24/extra-gen /var/tmp/kprog-tmp/xframe25-extra 1 < /dev/null`, using the existing task memory and process allocation. Compare their new B with the named retained objects; reuse the retained verdict for equal B, and use vindex claim/add plus the stock per-program guest loader for each changed B's first verdict. Keep their logs on `/workspaces`. Do not start a second accepted-control job.

Refresh the receipt using `/workspaces/kprog-raw/xframe24/snapshot25.py` followed by `write-notes25.py`; the snapshot directory is `receipt25/`. Continue generation and first loads through all named requests, recording each next first error. Land with `wt.sh land xframe` only after a gain with no named accepted loss; otherwise retain the verdicts and candidate patch and use the task's drop path.

Active roots and helpers at this snapshot:
{ps}

The worktree was created 2026-12-04T04:48:17Z. Its three-hour deadline is 07:48:17Z. Preserve active work while coordinating its lifecycle before that deadline. Expected active-request completion window: 06:55-07:25Z, estimated from the currently observed compiler stages. The remaining cohort and controls have no measured completion time; the predecessor estimated the full queue at 07:00-08:30Z, which extends beyond the deadline. Check live PIDs and exit files before resuming. The two current compiler workers are progressing; no credential or transport blocker is present.
''')
print('notes written; candidate completed',snap['candidate_completed'],'of',snap['cohort'])
