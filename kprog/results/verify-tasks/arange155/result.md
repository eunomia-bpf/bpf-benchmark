arange155: existing diagnostic collection recovery queued; no production change landed.

Saved restoration commits:
73534d86a0 Shorten copy-tail value lifetimes and select only the updated tag word.
c592ecf24a Limit dynamic tag updates to the selected word.
These restore the saved chain on master 214894f716 and retain current master's independent saved-tag handling. The worktree was saved/dropped at /workspaces/kprog-raw/worktrees-saved/kprog-arange155-20261206T233647Z.

Counts before -> after: Tetragon 0/17 -> 0/17; Tracee 1/6 -> 1/6; arm64 census reference 263/349 -> 263/349; named requests 0/4 -> 0/4. Generation 0, new loads 0, claims 0. No verdict changed.

Blocker: arange154's existing full-run counters have not arrived. Relay req/arange155-1.sh (status only) and req/arange155-2.sh (existing artifact recovery only) are pending. No new diagnostic was started. The scripts passed syntax parsing (3/3).

Pending processes: preceding local server PID 475132 at 10.42.1.20:19854; recovery upload server PID 643353 at 10.42.1.20:19855. Preceding Spark worker launch PID 2052164 (current status unknown); worker files /home/yunwei37/kprog-verify/arange154/{worker.log,guest.log,counters.json,identity.json,arange154-diagnostic-result.tar.gz}. Recovery worker PID will appear in spark-relay/res/arange155-2.out and /home/yunwei37/kprog-verify/arange155/recovery.pid. Expected finish: within 10 minutes after relay service resumes, conditional on retained remote artifacts. Recovery does not create another guest.

Expected local outputs: /workspaces/kprog-raw/arange155/{arange155-recovery-result.tar.gz,recovered/,collection-summary.json,collection.done,collection-analysis.log}. If the original archive exists, collection invokes arange154/analyze_counters.py only when analysis.done is absent; its outputs stay under arange154. The recovery server stops itself after collection. If collection analysis fails, inspect collection-analysis.log and stop only the recovery server after verifying its command line.

Exact next step: read relay responses and collection-summary.json. If collection is absent, inspect the existing recovery worker log via relay; recover artifacts only. If the archive is absent but counters exist, inspect retained worker/guest logs, identity and sequence/overrun evidence before parsing those existing counters; do not initiate a new diagnostic. Once valid counters are available, compare arange154's leading native groups with arange151/counter-summary.json (P0x16b4 4,955,334; P0x1680 1,876,737), then restore the saved chain in a fresh wt.sh worktree on current master. Make one faithful lowering change for measured shared sites, with frames <=512 B and current freeze-open evidence. Generate the four still-refused named requests, compare each against its latest retained B using bsame.py, claim changed B, load each eligible changed B once in a 16 GiB guest, retain actual verdicts, and land only on named gains; otherwise save/drop with measured instruction evidence. Receipt: kprog/results/verify-tasks/arange155/README.md.
