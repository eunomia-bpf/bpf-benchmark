Item b is still open. The archived x86 check establishes worker execution
and native program activity, but does not establish policy-event parity.

The existing `review_policy_work.py` records zero POST growth in all maps
with repeated samples. Decoding all ten action counters gives no additional
action growth. Baseline samples at 94.50 and 97.76 seconds include workers;
its 103.83 sample is after the 102.91 measurement finish. Native samples
at 148.39 and 155.20 seconds precede observed workers; only the 299.33
sample includes workers, before finish at 307.96. There is no native
post-worker map sample. The observer records an ENODATA exception.

`policy_stats.h` defines POST at action index 1. `process.h:632` and
`process.h:656` increment it after successful output; output errors update
`tg_stats_map` and return first. The archived collector records metadata
for those per-CPU error maps, but no values: their total lookup size exceeds
the collector's 65,536-byte query cutoff. Thus zero POST growth cannot
distinguish missing events, selection effects, or failed event output.
It does not establish a defect confined to native execution.

The archived program metadata also lacks map IDs/policy identity. A targeted
read-only capture must associate hooks/policies with their maps and bracket
observed workers while reading both success and full send-error counters.
This can use the same image and frozen functional subset outside CPUs 0–7;
no workload, startup timeout, benchmark framework or image change is needed.
No new acceptance gate is introduced. Raw observations, counter vectors,
query omissions and provenance are in `archived-gap.json`; originals stay
in the published retry archive. Item b remains unfinished until those
observations are collected and interpreted.

The first targeted capture attempt (`live-check/`, PID 1863683) stopped in
its make dry run before starting a guest. Recursive `make -n check` executes
its logging loop, while the directory-creation line is only printed; this
produced a missing-log-directory error. The failed controller and dry-run
log are retained. The recipe now gives dry-run logging its own existing
directory, so its synthetic case row cannot enter the actual check ledger.
No benchmark/image change or completed Tetragon measurement resulted from
that failed preparation. The next attempt uses a new raw-output directory.
