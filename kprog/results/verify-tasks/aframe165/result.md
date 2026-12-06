Arm64 manifest-only request reconciliation

Snapshot 2026-12-06T09:16:59.624506+00:00. Generation and verification source 6b88f118bfa96ac8fc76387ab478c7f69a4f9873, already on master. Production changes: zero. The cohort is the 24 manifest requests absent from the indexed 325-request set in aframe162.

All 24 original manifest rows have empty entry and native-object fields. The earlier existence check used Path("") and therefore tested the current directory; the metadata paths and raw source bytecode files exist, while those rows do not identify native ELF files. Twenty-two captures record a successful native-link proof step followed by a frontend compile ending with exit status -9. Their failed-generation cleanup removed the generated native ELF and B. Two captures, Tetragon post-zI4Shd and Cilium post-m1Ugyx, contain raw source bytecode and metadata with no generation record. No checker instruction exists for these historical failures. inventory.json records each request, original log, failed command, return code, raw instruction count and content digests.

For the 22 historical generation errors, the recorded native-link command supplies the entry symbol. A retained native ELF from the same application and run is byte-identical to the frozen application object, and the entry is present in its symbol table. The recovered request manifest records that ELF and entry. Tracee inner-map shapes come from same-run retained contexts with matching outer-map fields; all matching shapes agree. OTel shapes come from the original run's map-create and program-load records, using inner_shapes.py. shape-provenance.json records the evidence per map.

Generation runs with two workers on CPUs 8-19. Only generation inherits the 6 GiB address-space bound. Changed B uses bsame.py canonical identity and the shared vindex claim/add protocol; there is no earlier B for these request ids to compare. Retained and busy claims stop before a load. First loads run in 16 GiB Spark KVM guests. Each completed load is summarized with vlog.py. programs.tsv and records.json retain verdict and generating source identities.

Statuses: {"generation-error": 3, "generation-pending": 19, "native-input-missing": 2}. Actual first loads: 0. Retained verdict reuse: 0.

Accepted / total, fixed aframe162 snapshot before this cohort -> after this cohort. The 325-request column is the explicitly named indexed baseline set; concurrent tasks retain their separate measurements.

| Application | Manifest before | Manifest after | Indexed baseline |
| --- | ---: | ---: | ---: |
| bcc | 23/23 | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 | 27/27 |
| katran | 1/1 | 1/1 | 1/1 |
| otel | 6/13 | 6/13 | 6/6 |
| tetragon | 66/115 | 66/115 | 66/114 |
| tracee | 137/169 | 137/169 | 137/154 |
| All | 260/349 | 260/349 | 260/325 |

Arithmetic correction: the total sums the six application rows. The README total row in receipt 2d60aa3e counted the baseline total row a second time; the per-application counts in that receipt are unchanged.

Background processes: {"cleanup": "802994", "driver": "798746", "generate": "798744", "server": "798745", "spark1_worker": "1896494", "spark2_worker": "1641708"}. Raw output: /workspaces/kprog-raw/aframe165/. Generation timeout is 6000 seconds from launch; expected generation finish is before 2026-12-06T10:55:18.711293+00:00, and the worktree cleanup deadline is 2026-12-06T11:05:18.711293+00:00. Relay requests aframe165-001 and aframe165-002 start Spark workers and record their remote PIDs in spark-relay/res/aframe165-00N.out. The driver removes the unchanged task worktree after generation and packaging. The cleanup process bounds its lifetime.

Exact next step: After driver.done appears, read generate.rc, records.json, jobs.json and pipeline-error.txt if present; run report.py --commit to capture the final cohort counts and first-load summaries. The driver owns collection and index additions; do not repeat claims or loads. For post-zI4Shd and post-m1Ugyx, recover the original native ELF and exact entry from retained artifacts, then generate only those two inputs. Their raw bytecode hashes and instruction counts are recorded; matching instruction counts alone does not identify P.

Blockers: the two never-generated captures have no recorded native ELF or entry. Completed generation errors remain recorded with their compiler diagnostics; unfinished requests are owned by the background pipeline until completion. No performance or paper work ran.
