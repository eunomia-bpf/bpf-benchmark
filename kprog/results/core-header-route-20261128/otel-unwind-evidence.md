# OTel useful-work evidence in the diagnostic check

Same image c441ba317cc9 and application2689a430, chain1651946, actual run x86_kvm_corpus_20261128_201217_261980. OTel app/case passed;14 native replacements, no native-install or poison-marker failures. Other apps remain outside this partial review.

Two snapshots inside each actual measurement window show increasing C metric keys5/6:

|phase|snapshot uptime|unwind-attempt growth|unwind-frame growth|max captured stack|max tail calls|
|---|---|---:|---:|---:|---:|
|eBPF|96.32→100.95|38736593|35581047|35|10|
|native|129.08→133.40|36203033|33234347|34|10|

Both late snapshots were outside their measurement windows and were excluded from growth. Every one of ten perf_progs target IDs in both inside-window native captures matches a recorded native program ID. Actual records use the canonical packaged producer's DWARF layout, whose SHA matches the accepted producer inventory; source C enum keys5/6 are used rather than exported Go metric IDs.

This establishes useful unwinding engagement in both paths for this diagnostic run. It does not establish identical dynamic event counts, every interpreter path or event delivery, and is not a speed result. The first run's missing snapshots remain missing; the current work evidence does not rewrite that run. The original Tracee startup exit255 remains an unresolved failure; the current full check is still running, so this is not all-six acceptance or rotate readiness.

Exact layouts, per-CPU records, map IDs, targets and metric observations are in otel-unwind-targets-20261128T2018Z.json; the initial extraction is retained in otel-unwind-work-20261128T2017Z.json. Active raw snapshots remain untouched until the check closes and its archive is committed and verified.
