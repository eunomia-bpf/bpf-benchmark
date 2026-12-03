# arm64 census: refresh retained checker refusals

Snapshot 2026-12-03T19:31:54.564637+00:00. Predecessor: kprog/results/verify-census-arm64/20261203T155038Z (812fb9e4fc). Starting master 40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4; receipt head e82d85e1bdca90d32f3aade880ffabd233e89cbc.

All 325 requests with P retain a checker verdict. This snapshot has 196 accepted and 129 refused. Of the 134 older refused translations selected for regeneration, 10 changed B received one stock-checker load each, 0 equal B retained their previous verdict, and 124 refreshes remain. The accepted B from the predecessor remain retained with their original source identities.

| Application | Before accepted / with P | After accepted / with P | 12-02 accepted / with P |
|---|---:|---:|---:|
| bcc | 23/23 | 23/23 | 22/23 |
| cilium | 24/27 | 26/27 | 10/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 5/6 | 6/6 | 4/6 |
| tetragon | 65/114 | 66/114 | 49/114 |
| tracee | 73/154 | 74/154 | 62/154 |
| total | 191/325 | 196/325 | 148/325 |

Against the 12-02 baseline: 48 refused-to-accepted and 0 accepted-to-refused. transitions.tsv lists each baseline transition. No accepted-to-refused request requires attribution or a new problem task in this snapshot.

Every refreshed B was compared with its retained B using the coordinator comparison utility. refresh.tsv records the comparison, candidate source interval, candidate hash, load state and existing single-problem task receipts that name that request. verdicts.tsv records each actual retained or new checker verdict with the source start/end commits, B hash, checker message/index, processed instructions, log and verification-tool identity. A pending refresh retains its earlier checker verdict and source identity. Equal B retain the earlier source and verdict; their candidate generation identity remains in refresh.tsv. New source intervals are recorded as observed rather than assigned to one master revision.

before-vlog.tsv contains the first one-line view of all 134 original refusals. vlog-summary.tsv is the first view of all new checker logs. evidence.tar.gz retains predecessor identities, new input manifests, transferred-file and binary identities, stock-kernel identity, guest shutdown records, new per-program results and generation records. Each completed Spark input archive was hash-checked before loading and its result archive is tied to that exact input hash. The verification executable source commit and verification script tree commit are recorded separately for every load batch.

Generation runs at most three requests concurrently on lab CPUs 8-19. Spark loads use two concurrent loads in each of two independent KVM guests. No production source or performance baseline was changed.

Next: continue the retained generation/scheduler/Spark workers from /workspaces/kprog-raw/acensus2/acensus22/. Start with refresh.tsv, comparisons.json, jobs.json, generate.log and the process records in the handoff result.md. Collect each new result archive and run report.py. Each remaining refresh needs its generated B comparison, then one load only when different. Newly landed generator changes after a candidate source interval remain visible through that interval; this snapshot makes no claim that all B share the receipt HEAD.
