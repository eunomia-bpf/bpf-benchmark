# Tracee arm64 history: 0.338 and 0.393

Offline analysis of the two Tracee family values in
[arm64-stats-20261201](../../arm64-stats-20261201/README.md), performed
2026-12-03 UTC. The retained counters locate most native time in the two
raw syscall wrappers and the separately attached `trace_sys_enter` and
`trace_sys_exit` programs. The run directories retain counters, sizes,
workload output and configuration. They retain no machine-code objects or
application lifecycle/load logs, so they support a program-level location
of the cost, while the instruction-level cause remains open.

## Source chain and arithmetic

`summary.tsv` -> `stats.tsv` in `arm64-stats-20261201` ->
`timing-history-20261127/all-runs.tsv` ->
`corpus/results/<run>/details/apps/tracee__monitor.json`.
The statistics receipt was committed in `af22404ef746e75c7b740ba4df3b966663c6d90f`.
The source rows were read at `702e2886de383b1068b2e29d31bf9af893df08f9`.

The [run ledger](runs.tsv) enumerates all 48 members from the two
`stats.tsv` rows, records exact integer phase totals, configurations, reported
program counts, load-report references and SHA-256 hashes of the three
source JSON files carrying those facts. Each directory also has
`details/progress.json`. Baseline is eBPF; post_rejit is native as labelled
by the existing history scanner. Counters with positive calls contribute;
each phase mean is total nanoseconds / total calls. The family ratio is
the ratio of the two pooled means, preserving every member.

| Source row in stats.tsv | Runs | eBPF total ns / calls | Native total ns / calls | eBPF / native ns per call | Ratio |
| --- | ---: | --- | --- | --- | ---: |
| qemu-20260530 / Tracee | 2 | 18,741,867,680 / 1,162,339 | 26,669,333,136 / 558,982 | 16,124.270 / 47,710.540 | 0.337960329 |
| aws-202606 / Tracee | 46 | 1,073,965,070,546 / 1,162,795,987 | 1,326,063,675,603 / 564,628,342 | 923.606 / 2,348.560 | 0.393264666 |

These round to the recorded **0.338** and **0.393**. The history TSV stores
phase means rounded to one decimal place; this receipt also retains the
underlying integer sums. The existing summary and all run numbers stand.

QEMU members are
`arm64_qemu_corpus_recorded_20260530_vmclock_000004_787802` and
`arm64_qemu_corpus_recorded_20260530_vmclock_000005_549033`.
Their individual ratios are 0.335173 and 0.340826, with 167 programs per
phase and 59 positive-call records per phase. Both use one 10-second
sample and one warmup. Their guest timestamps start in 1970; the retained
directory label supplies the recorded 2026-05-30 date.

The 46 AWS members run from
`aws_arm64_corpus_20260614_185921_546771` through
`aws_arm64_corpus_20260618_051217_222929`. This family pools several settings:
1/3 samples, 1/3/5/10/30/180 seconds, and 42/151/152/159/166/167 programs per
phase. Its 46 entries comprise 16 with 167 programs, 24 with 151, two each
with 42 and 166, and one each with 152 and 159. Each run keeps its own row.

## Where the counters place the cost

[hotspots.tsv](hotspots.tsv) sums the three name/type groups in each family
and phase. The kernel truncates names: `tracepoint__raw` combines two raw
syscall wrappers, preserving both instances. A name-group mean is not an
individual wrapper measurement. IDs identify records inside a run, not
cross-phase identities. Contributions below divide each group's time by
all positive-call records' calls in its own phase; they add to that
phase's overall mean.

| Family | Group | eBPF / native group ns per call | eBPF / native contribution ns per all phase calls |
| --- | --- | --- | --- |
| QEMU | tracepoint__raw, two per run | 17,009.325 / 39,108.982 | 7,049.231 / 15,568.955 |
| QEMU | trace_sys_enter | 20,447.067 / 65,214.693 | 4,237.624 / 12,992.025 |
| QEMU | trace_sys_exit | 10,929.579 / 51,725.331 | 2,263.860 / 10,289.323 |
| AWS | tracepoint__raw, two per run | 855.734 / 1,728.407 | 365.356 / 738.189 |
| AWS | trace_sys_enter | 964.184 / 2,883.248 | 202.903 / 598.114 |
| AWS | trace_sys_exit | 1,011.868 / 2,895.242 | 212.801 / 600.149 |

Together these groups account for **81.429% of QEMU native time** and
**82.453% of AWS native time**. Their contributions to the phase mean rise
from 13,550.714 to 38,850.303 ns in QEMU and from 781.060 to 1,936.452 ns in
AWS. These are within-family counter decompositions, with each phase's
own call population.

The first AWS member, `20260614_185921_546771`, records 931.789 / 3,434.963
ns per call (0.271266). Native IDs 288/290 (`trace_sys_enter/exit`) take
4,409.043/4,448.056 ns per call; the raw pair IDs 276/282 takes 2,535.547 ns
per call as a group. Those groups account for 83.894% of native time.
The QEMU members and this AWS member report identical sizes for these
native entries: enter 7,960 JIT bytes / 504 translated bytes; exit
8,008/504; raw pair 360/40 and 416/40. Their baselines report
8,208/13,688; 8,240/13,744; and 320/248 plus 352/304 respectively. This
is a size correspondence; the JSONs provide no content hash for those
installed programs.

Two further adverse AWS records separate the remaining work. In
`20260617_133128_454204` (0.255102), enter/exit native sizes are 5,704/24
and 5,712/24 and their means are 4,490.903/4,483.999 ns; the raw pair mean
is 2,612.820 ns. In `20260617_135122_942964` (0.544943), enter/exit are
5,008/24 each and 437.741/405.390 ns, while the raw pair remains
2,477.980 ns and contributes 61.057% of native time. The latter record
locates the residual cost in the raw-wrapper group independently of the
two named direct-hook programs. Sizes alone do not select an instruction.

## Configuration, lifecycle and retained material

All 48 application JSONs name `stress_ng_tracee_syscall_hot`; their phase
workload records retain the stress-ng command, configuration, stdout,
stderr, duration and return code. The selected stressors are cap, set,
sigfd, eventfd, kill, futex and prctl. The accompanying result JSONs retain
warmups, BPF-stats mode and a module-load snapshot. All 48 application
statuses are `ok`.

Twenty-five entries (the two QEMU members and 23 AWS members) record
`skip_rejit=true` and `rejit_result={mode:loadtime,status:skipped}`, with the
17-entry pass list recorded in metadata. Twenty-three AWS entries record
`skip_rejit=false`, `enabled_passes=[noop]` and a successful loadtime result
with named `details/loadtime-plans/tracee__monitor.json` and
`details/loadtime-reports/tracee__monitor.jsonl` paths. All 46 referenced
plan/report files are absent from the retained directories.
A skipped optimizer stage is recorded as such; it does not identify the
native object that was installed.

Each of the 48 named run directories contains exactly four JSON files:
metadata, application, result and progress (192 files total). They contain
no ELF, native assembly, installed JIT bytes, BPF instruction dump, original
program tag, native-object hash, compiler command/build revision, kernel
configuration/revision, application startup/shim log, teardown log or
tail-call-map population. Workload stdout and the module snapshot are the
logs that remain. The current sources/objects are therefore not assigned
as the objects of these runs.

## Source lead and next offline step

A historical source snapshot is available at
`9e901f868df49551b093691ce0298418ea1b0ca1` (also `b940093d4e^`).
Its Tracee `tracee.bpf.c:306-355` has both named direct-hook programs call
`init_program_data`, followed by additional task/syscall/compat work.
`common/context.h:136-148` obtains the current task and calls
`get_current_task_syscall_id`; `common/task.h:43-62` reads task flags,
obtains registers, reads the syscall ID and checks compatibility.
`common/arch.h:31-56` uses BPF_CORE_READ for arm64
`thread_info.flags` and `pt_regs.syscallno`.
The raw-exit source at `tracee.bpf.c:184-198` reads the syscall ID, checks
compatibility, and dispatches a tail call. These identify concrete places
to inspect helper lowering and dispatch once the original code is located.
The run metadata does not bind that source snapshot to its build.

A further instruction-level diagnosis needs the original native ELF or
installed JIT dump, matching baseline BPF dump/tags, compile command and
load/shim log for an adverse member. Search an existing external archive
for that retained material, then statically follow those read/helper and
tail-dispatch paths, including which target the populated map selects.
Those artifacts would distinguish excess helper work, code generation
and dispatched target work. Any faster lowering must preserve the same
reads, error behavior and target semantics under the design's link-time
optimization rule. This receipt establishes the next code locations;
it establishes no instruction-specific speedup or production change.

The analysis read 48 application records / 14,714 phase program records.
Raw inspection scripts, complete instance ledger, file inventory with
hashes and arithmetic logs remain at `/workspaces/kprog-raw/patracee/`.
No guest, compiler, benchmark, performance tool or timing-image build was
invoked. Production lines changed: 0. Verification acceptance counts:
unchanged; this task loaded no program. Completion is the documented
retained-material boundary above.

## Receipt checks

An independent Decimal calculation from the original JSON integers matches
both recorded three-decimal family values. The 48 member sets, source
hashes, phase totals and all 12 hotspot rows were checked against those
JSONs; all agree. All 112 retained phase workload samples have return code
zero and the same recorded stressor configuration. These are offline
checks of the retained records.
