# Remaining arm64 historical families: retained-data analysis

Offline analysis of the 18 requested family/application cells, 2026-12-03 UTC.
The 110 contributing application records occupy 109 run directories and contain
13,002 phase-program records. Every original run, ratio and family membership
is preserved. Production lines changed: 0. Timing runs, builds, guests and
verification loads started: 0.

The retained material locates three concrete mechanisms: native-link/installation
failures in the undated QEMU families; the Kinsn and map-inline transformations
in the two autumn Katran families; and the Cilium native recipe's transition
from MAX to AGENT options across Spark versions. Counters locate the remaining
charged work by program group. Exact instruction-time allocation requires the
installed code and live link inputs that these executions did not retain.

## Source chain and arithmetic

[summary.tsv](../../arm64-stats-20261201/summary.tsv) supplies the 18 cells below.
[stats.tsv](../../arm64-stats-20261201/stats.tsv) supplies every member run ID.
Historical members join to
[all-runs.tsv](../../timing-history-20261127/all-runs.tsv) and then
`corpus/results/<run>/details/apps/<application>.json`. Spark members join to
[members.tsv](../../pooled-timing-20261201/members.tsv), then the named
`/workspaces/kprog-raw/arm64-spark-run*/<host>/[root/]workspaces/repository/corpus/results/<run>`.
The optional `root/` is resolved by checking the two concrete paths.

The persistent [run ledger](/workspaces/kprog-raw/pafamilies/runs.tsv) has one row
per member with its exact path, application SHA256, source row, settings,
phase counters, parser cutoff, image/source labels and logged replacement/error
counts. `programs.tsv` retains all program IDs and zero-call records;
`inventory.tsv` enumerates files inside these named directories. Kernel-truncated
names are grouped with program type, retaining every instance in that ledger.
IDs identify records within a run. Grouping a name does not pair attachments
across phases.

`scan.py` in timing-history uses positive-call records. The Spark pooling reader
uses the archived parser's >=100-call threshold. This receipt retains those
respective conventions. A family ratio is
`(sum eBPF ns / sum eBPF calls) / (sum post ns / sum post calls)`.
Historical `all-runs.tsv` retains means rounded to 0.1 ns; this analysis also
reads the original integer sums. All 18 raw-counter ratios round to their
existing three-decimal family values. Their original tables are unchanged.

The history table labels `post_rejit` as native. The concrete phase operation
is also recorded here: the autumn Katran logs describe BPF optimization passes;
other logs record native-loader replacements. Metadata pass lists alone do
not identify the native ELF that was loaded.

| Application | stats source / family | Runs | eBPF / post ns per call, original integer sums | Existing ratio |
| --- | --- | ---: | ---: | ---: |
| BCC | aws-202606 | 4 | 186.650 / 195.014 | 0.957 |
| BCC | qemu-other | 19 | 114.861 / 124.585 | 0.922 |
| BCC | spark-runs | 8 | 94.206 / 99.859 | 0.943 |
| Katran | qemu-20260530 | 2 | 2380.339 / 2193.673 | 1.085 |
| Katran | qemu-20260610 | 1 | 2274.838 / 2234.882 | 1.018 |
| Katran | qemu-20260924 | 2 | 1369.625 / 1372.163 | 0.998 |
| Katran | qemu-20261006 | 1 | 2127.865 / 2044.730 | 1.041 |
| Katran | qemu-other | 16 | 199.775 / 193.049 | 1.035 |
| Katran | spark-runs | 7 | 168.800 / 175.597 | 0.961 |
| OTel | aws-202606 | 1 | 2555.596 / 2518.889 | 1.015 |
| OTel | spark-runs | 7 | 270.715 / 263.013 | 1.029 |
| Cilium | qemu-20260610 | 1 | 9735.689 / 9799.499 | 0.993 |
| Cilium | qemu-other | 10 | 1123.304 / 1122.724 | 1.001 |
| Cilium | spark-runs | 7 | 1018.385 / 1036.714 | 0.982 |
| Tetragon | aws-202606 | 1 | 1181.934 / 901.085 | 1.312 |
| Tetragon | qemu-other | 11 | 453.917 / 470.790 | 0.964 |
| Tetragon | spark-runs | 6 | 440.226 / 313.856 | 1.403 |
| Tracee | spark-runs | 6 | 366.211 / 242.618 | 1.509 |

## Configuration and code-version correspondence

All selected Spark records have three 180-second samples per phase and one
warmup; their result JSONs say `skip_rejit=true`. Their post shim logs record
native replacements. The long enabled-pass list in metadata belongs to the
skipped optimizer stage and does not establish that those passes executed.

The undated QEMU groups mix three-by-180-second and one-by-10-second records:
BCC 1/18, Cilium 1/9, Katran 2/14 and Tetragon 2/9 respectively. All retain
one warmup and `skip_rejit=true`. Katran's early dated runs use pktgen threads
[0,1]; the undated and Spark families use [0,1,2,3]. All retain 64-byte UDP
packets to 10.100.1.1:8080, clone_skb=0 and start_xmit. BCC retains the
syscall/cap/set/sockfd stressors; Tetragon retains
eventfd/mmap/udp/sock/sockfd/sockpair; Tracee retains
cap/set/sigfd/eventfd/kill/futex/prctl. These are recorded settings, with no
change or hypothetical runtime condition attached to a number.

The Spark cell pools several versions. Batch labels from members.tsv are:

| Batch | Image label | Source label | Existing provenance |
| --- | --- | --- | --- |
| run5 | dcf4a1aef | dcf4a1aef | [run5](../../arm64-spark-run5-20261123/README.md) |
| run6, run7 | 30e401e37 | 30e401e37 | [run6](../../arm64-spark-run6-20261124/README.md), [run7](../../arm64-spark-run7-20261124/README.md) |
| run8 | 7a11cb60285a | 4ce03654f | [run8](../../arm64-spark-run8-20261126/README.md); copied progress calls its root b993404db and kernel Image eb774da0 |
| run9 | 43f4b317480f | eb4a16a9e | [run9](../../arm64-spark-run9-20261129/README.md) |
| run10 | f4324f7fb6b4 | 6637b897d | [run10](../../arm64-spark-run10-20261129/README.md) |
| run11 | 83f826c39859 | 2861f14c3 | [run11](../../arm64-spark-run11-20261129/README.md); its description names efda1c107's map-identity fix |
| run13 | empty in members.tsv | empty in members.tsv | copied progress.log:180,183 records runtime 67ca19e0c308, loader d70f85b0, Image 0977c4b2 / kernel 7647a62dea39 |

Run13 contributes BCC and OTel. The Cilium timeout has no completed post result
in this summary; its retained lifecycle is already covered by
[pactimeout](../pactimeout/README.md). The later run18 numeric-helper binding
failure and compatible rebuild belong to
[parun18](../parun18/README.md); they are separate records from these members.

## BCC: 0.957, 0.922 and 0.943

The AWS family has two one-by-10-second `kinsn` records with an executed
loadtime-optimizer result and two skipped-optimizer records, one 10 seconds and
one three-by-180 seconds. All four retain 23 program records per phase. The
post `sys_enter` group consumes 33.97% of post time, `sys_exit` 29.93%.
Their group means are 139.352/146.617 and 112.664/129.157 ns (eBPF/post).
The four named run directories retain JSON counters and workload/module
snapshots; their referenced loadtime reports, native ELFs, compiler identity
and shim lifecycle logs are absent. The snapshots name 11 arm64 modules;
that inventory alone does not identify a particular program's installed body.
This family reaches a program/configuration boundary for instruction attribution.

The 19 undated QEMU logs record 382 completed native replacements and 55
failed attempts: five proof links, ten kernel links, five missing
`bpf_arm64_native_lab_emit` BTF lookups, 15 oversized blob writes, and 20
missing debugfs blob opens. Runs ending `000006_416478` and `000009_438459`
have zero completed native replacements. The 19-member pool is retained in
full. Its post `sys_exit` group is 100.801 ns versus 87.042 eBPF and
contributes +6.055 ns to the overall post-minus-eBPF mean of +9.724 ns.
`sys_enter` contributes +3.766 ns. These contribution differences include
each phase's own invocation weights.

Spark's eight logs record 184 completed replacements and no failed attempt.
`sys_exit` is 76.163/87.912 ns and supplies +4.993 ns of the +5.652 ns
application mean difference; its share of post time is 38.60%.
The existing [pabcc](../pabcc/README.md) locates ordered atomics, start/data
hash lookups, clock calls and stack work in root-i syscount inputs. Its
183-instruction sys_exit and ordered LDADDAL sites belong to that retained
root-i object, while these Spark versions retain their own identities above.
The existing run8/9 attribution joins sys_exit's original tag to
`syscount.native.o`; that is the relevant body to inspect in any retained
version-specific link cache. Exact installed instructions are absent here.

A faster faithful translation can eliminate surviving generic hash/helper
indirection and improve register allocation through ordinary LTO with actual
map/ABI facts. The stock program's atomic ordering and latency operations
remain required. Missing symbol/debugfs support explains the recorded
installation failures; repairing such support addresses installation coverage,
with no measured timing benefit established by this receipt.

## Katran: six families

May's two records are one-by-10-second skipped-optimizer runs, with one
`balancer_ingres` record per phase. June's shared Cilium/Katran directory,
`arm64_qemu_corpus_recorded_20260610_vmclock_000005_357787`, is also
one-by-10 seconds and records an executed `kinsn` optimizer. Neither retains
its referenced reports, native P or installed code. Their single-program
counters and configurations are the concrete available attribution.

The September family has two three-by-30-second runs. Both preserve shim
logs and full pass reports, with zero native-loader replacement lines:

| Run suffix | Applied entry steps | BPF instruction slots, before -> after |
| --- | --- | --- |
| 000011_741370 | rotate 20 sites; extract 1; endian_fusion 9; bulk_memory 28; prefetch 6; cond_select/ccmp 0 | 2542 -> 2527 -> 2527 -> 2536 -> 2531 -> 2543 -> 2543 -> 2543 |
| 000011_781867 | combined kinsn: rotate 20, extract 1 | 2542 -> 2527 |

The reports locate concrete instruction-count changes and the exact enabled
transformations. Dynamic site counts and installed JIT bytes were not kept,
so their individual time contributions are unrecorded. The retained 0.998
pools both members and their settings.

The October-labelled run is one-by-30 seconds with `map_inline`, 16 applied
sites and 16 recorded map-entry facts. It preserves its pre/post BPF bytecode
under `details/loadtime-workdirs/loadtime_1017_5/`: 2542 -> 2272 slots.
Static helper-1 sites fall 70 -> 44, helper-2 sites 4 -> 2, helper-5 sites
8 -> 6; pseudo-map immediate loads fall 66 -> 42. These are static bytecode
counts. Its provenance/start.json records source
`8f90c5a1200b71c21bf7ba54130e6095cf9e56c7`, start 2026-09-25T15:44:41Z and
`BPFREJIT_BENCH_PASSES=map_inline`; its directory keeps the existing
20261006 label. It also has zero native replacement lines. The existing
1.041 remains attached to this retained BPF-optimization execution.

The 16 undated QEMU logs have 13 completed replacements and three failed
kernel links, in runs ending `000002_936899`, `000003_103010` and
`000015_006491`. The first failure is log lines 58-62:
`__arm64_section_Some(SectionIndex(2))_addend_112 has no helper address`.
Those entries retain their eBPF after the failed link. The exact section-call
resolution is the located implementation defect; the complete family remains
1.035 with every member included.

Spark's seven members record seven replacements and zero failed attempts.
Their one charged balancer has means 168.800/175.597 ns. The existing
[pakatran](../pakatran/README.md) identifies concrete ordinary-LTO candidates:
the selected inner-LRU/fallback-LRU merge loses exact map identity at input
0x634 before the later lookup at 0xd6c; common live map-shape facts could
specialize the operation while keeping P's selected pointer and LRU semantics.
Constant-key stats-array lookup is a second candidate. Those offsets belong
to the retained root-i input, not recovered installed bytes for these older
members. The actual version-specific optimized proof, map plan and blob would
show surviving sites; their absence limits a per-family nanosecond diagnosis.
The autumn bytecode passes above and this native-LTO candidate each retain
their own pipeline identity.

## OTel: 1.015 and 1.029

The AWS record is `aws_arm64_corpus_20260614_041820_542790`, three-by-180
seconds, one warmup and skipped optimizer. Its 12 records per phase include
two positive-call programs. `native_tracer_e` accounts for 99.89% of post time
at 2557.198/2520.497 ns per group call. Its directory contains four JSON files;
source/ELF identity, link plan and lifecycle log are absent.

Spark's seven records have 12 rows per phase each, 91 logged replacements
and zero failed attempts. Almost all charged time is the tracer and its tail
chain; the pooled phase means are 270.715/263.013 ns. The run10/11 receipt
already localizes its within-tracer change and preserves equal 2968-byte
installed lengths while leaving actual bytes and targets open.

[paotel](../paotel/README.md) locates a physical sampling-register pointer
load, the volatile fallback-register copy and helper materialization in a
retained root-i object. Those are identified input operations with their own
provenance. LTO can specialize surviving helper/map calls using live facts;
removing required pointer or volatile reads changes P. The recipe snapshots
for Spark source labels retain `-mtune=neoverse-n1`, while their launch receipts
name Cortex-X925 CPUs; scheduling is a concrete compiler setting for later
authorized work, with no recorded speedup attributable to changing it.
Native/JIT bytes, frozen globals, bound map/helper plans and path frequencies
for these eight executions are the missing instruction-level material.

## Cilium: 0.993, 1.001 and 0.982

The June record shares Katran's run directory above. It has an executed
`kinsn` optimizer, 62/54 program rows and 3/2 positive-call records.
`cil_from_contai` supplies essentially all charged post time. Reports and
lifecycle/code artifacts named in its JSON are absent, leaving the active
entry and recorded optimizer configuration as the available location.

The ten undated QEMU logs record 841 completed native replacements and 196
failed attempts: 171 source-bytecode identity mismatches and 25 kernel links.
The mismatch lines identify the differing instruction and source object.
For the first member, `000002_185494`, a container-entry comparison differs
at instruction 32 in a map-immediate load; that log records eight completed
replacements. A source/loaded-program correspondence failed at those named
sites; the loader retained the existing eBPF there. This is a concrete
object-version/binding boundary, and no correspondence check is relaxed.
The `cil_from_contai` name/type group consumes essentially all post time
across the ten members; its exact native/tail composition varies by run.

Spark's seven logs record 588 completed replacements and four failed kernel
links. Its eligible counters are the two container entries in every run,
1018.385/1036.714 ns pooled. Time charged to the entry includes executed
tail targets. [pacilium](../pacilium/README.md) already resolves run17's
actual tail-map updates and locates the trace-output helper in root-i P;
that record's targets are not assigned to these earlier runs.

Source snapshots provide a version-specific configuration link here:
`dcf4a1aef` and `30e401e37` assign bpf_lxc.native.o the MAX_LXC options,
MONITOR_AGGREGATION=3 and CT_REPORT_FLAGS=0x0002. `4ce03654f`, `eb4a16a9e`,
`6637b897d` and `2861f14c3` assign AGENT_LXC, aggregation 0 and flags 0x0007.
The earlier MAX base already contains POLICY_AUDIT_MODE=1. The native
recipe therefore changes across members of this one pooled Spark cell.
The existing input comparison in pacilium locates the added
perf-event-output, clock and map sites in that configuration family.
Exact per-version installed code and frozen values remain necessary to
attribute the measured pool to those sites.

A faithful faster implementation can bind/inline required map and trace-helper
operations and optimize the resulting code with actual shapes and immutable
facts. Suppressing required notifications or changing auditing is a program
change. The five existing x86 receipts, including
[pxcilium](../pxcilium/README.md), supply their own architecture-specific
installed-code and dispatch evidence; their addresses and timing costs remain
with those executions.

## Tetragon: 1.312, 0.964 and 1.403; Spark Tracee: 1.509

AWS Tetragon's single three-by-180-second record is
`aws_arm64_corpus_20260614_073219_040724`, 287 rows per phase and 34
positive-call records. Its post time is concentrated in generic kprobe
(51.03%) and tracepoint (48.04%) groups. The four JSON files retain counters,
module/workload snapshots and a skipped optimizer result, with no source/ELF
hash or lifecycle log. Exact instruction attribution reaches that boundary.

The eleven undated Tetragon logs record 854 completed replacements and 609
failed links: 382 kernel links and 227 proof links. In the first member,
`000002_949312`, lines 546-571 locate a section-relative data relocation
beyond a 32-byte section, a section-call helper without an address, and a
missing native tail-call stub for execve_rate. Those are concrete linker/ABI
failures; retained logs and phase records preserve their fallback behavior.
The pooled generic tracepoint group is 384.226/417.653 ns and contributes
+19.238 ns to the +16.873 ns overall post-minus-eBPF mean. Generic kprobe
contributes -2.335 ns; all groups' contributions reconcile the total.

Spark Tetragon's six members record 1728 replacements and no failed attempt;
its retained ratio is 1.403. The two generic groups and their tail chains are
the charged program locations. [patetragon](../patetragon/README.md) already
locates the constant-key process_call_heap/config_map lookups and the shared
frozen-IR path's LPM-only map-fact input in root-i P. Carrying actual live array
facts into existing LTO can expose caller/key folding while preserving the
selected map and operations. Its old/current thread_pid sites also keep their
own object/BTF provenance; their timing contribution to these historical
members is unrecorded. Full installed policy tail state, optimized proofs and
bound call addresses are absent from these execution directories.

Spark Tracee's six members retain 167 program rows per phase and 1014 logged
replacements with zero failed attempts; its pooled ratio stays 1.509.
The existing [run8/9 attribution](../../arm64-run8-9-regressions-20261129/README.md)
resolves original tag `63696dbb67b3069f` to the raw syscall-exit wrapper, rather
than choosing between two truncated `tracepoint__raw` names. It identifies
compatibility reads, sys_32_to_64_map and sys_exit_init_tail references.
The [run10/11 attribution](../../arm64-run10-11-regressions-20261129/README.md)
retains the separate raw-exit and direct syscall-exit counter movements.
Their installed wrapper lengths do not recover the dispatched targets' work.
The earlier [patracee](../patracee/README.md) supplies the AWS/May source and
artifact boundary; those runs retain their own numbers. The next static
Tracee target is the original tagged raw-exit body together with its selected
tail chain and live map bindings, preserving the required reads and dispatch.
These Spark directories have no installed instruction bytes or tail-map
content snapshots to finish that allocation.

## Counts, retained products and completion

Counts are timing-record rows and logged load operations. Verification census
acceptance/refusal counts are unchanged; this task loaded no program.

| Application | Application records, before -> after | Phase-program rows eBPF/post, before -> after | Logged completed native replacements, before -> after |
| --- | ---: | --- | ---: |
| BCC | 31 -> 31 | 713/713 -> 713/713 | 566 -> 566 |
| Katran | 29 -> 29 | 29/29 -> 29/29 | 20 -> 20 |
| OTel | 8 -> 8 | 96/96 -> 96/96 | 91 -> 91 |
| Cilium | 18 -> 18 | 1466/1117 -> 1466/1117 | 1429 -> 1429 |
| Tetragon | 18 -> 18 | 3423/3316 -> 3423/3316 | 2582 -> 2582 |
| Tracee | 6 -> 6 | 1002/1002 -> 1002/1002 | 1014 -> 1014 |

Read HEAD for the counter ledger was
`0623129c22fd0689317ff2f1b0d57c50ba041ef2`. Persistent analysis material is
`/workspaces/kprog-raw/pafamilies/`: analyze.py, logs.py, finalize.py;
analysis.json, runs.tsv, programs.tsv, inventory.tsv, logs.json,
static-sources.json, pass-reports.json, october-bytecode.json, checksums.json
and their execution logs. Static scripts read existing files and Git objects.
No source tree is copied and no compiler is invoked.

`finalize.py` independently re-reads all original integer counters with exact
rational arithmetic, checks every phase total, all 18 three-decimal ratios,
110 application records and 13,002 phase-program rows. `checks.log` records
all checks passing. SHA256:

- runs.tsv: `7e202c7f806e085201f843c7a8b62e193ee3a4c25ef63a38332e340491541733`.
- analysis.json: `b783c5646dcb60d0d232354ad9badf6c6e2a3c636c06dc0db4092c97e67b4c88`.
- logs.json: `0862e4b54546ec04f86ac1bc498c410c821cce8a0513961ce3504e238148a2dc`.

The autumn Katran transformation reports and native-loader failure messages
locate concrete configuration/instruction/binding mechanisms. For the other
cells, this receipt establishes program-level cost locations, source-version
correspondence where recorded, and the exact missing per-run material.
The next offline step is to inspect any already-retained original native/JIT
bodies, optimized proof, live link plan and policy/tail-map snapshot for the
named run, if an external archive holds them. Those materials are the blocker
to finer causal allocation. Any future production optimization belongs to the
design's generation flags or semantics-preserving LTO; performance remains
frozen and this task ends with this receipt.
