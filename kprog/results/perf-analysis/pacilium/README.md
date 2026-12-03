# Cilium arm64 run17: retained configuration and code

The retained inputs locate a concrete extra path in run17: MONITOR_AGGREGATION=0
keeps the container-entry trace notification, while the historical recipe's value 3
suppresses TRACE_FROM_LXC. The run17 entry contains a bpf_perf_event_output
relocation at object address 0xde80 (entry offset 0x350). The historical-source
entry contains no call to helper 25. Its 19 register-indirect calls all have
immediate helper IDs recovered in numeric-helper-sites.tsv.

This identifies a configuration-to-instruction difference. The retained material
does not partition the historical ratio gap into nanoseconds by setting or call.
The missing material and next static analysis target are listed below.

## Run and artifact identity

Run17 is arm64_qemu_corpus_19700101_000002_441202 on spark-9773, root i.
Its staging record is ../../arm64-spark-run17-20261201/README.md, staged HEAD
2d580b5303, image 248a36b5d66f. Root i's build source is
5aac302f8b5727f564252445d048fffe06724447.

audit.py reads the retained run17 JSON/log from
../../arm64-slow-attribution-20261202/raw/, the eight current Cilium objects and
manifest in .cache/qemu-arm64-root/artifacts/user/native-bpf/arm64/cilium,
and the eight historical-source objects and manifest in
/workspaces/kprog-raw/arm64-prev-version-x26-20261201/stage/cilium.
All nine current hashes match root i's build receipt. The historical-source set
was rebuilt on December 1 from bd6fae74be with its recipe plus -ffixed-x26
(../../arm64-prev-version-20261201/README.md). It is a retained reconstruction,
separate from the binaries installed during the May/June measurements.

inputs.tsv pins the input files by SHA256. summary.json names the inspected
repository HEAD and both recipe commits. The Cilium computational sources,
including bpf_lxc.c, lib/trace.h, lib/conntrack.h, lib/policy.h, ep_config.h
and node_config.h, are identical between those recipe commits. The only changed
paths under vendor/bpf/cilium are bpf/include/bpf/helpers.h and
bpf/include/linux/bpf.h.

## Recorded counters and counts

The retained application JSON gives these phase sums over programs with at least
100 calls; counters.tsv keeps every program, including zero-count tails.

| phase | eligible programs | calls | program time, ns | ns/call |
|---|---:|---:|---:|---:|
| eBPF | 2 | 583058686 | 585069793984 | 1003.449238 |
| native | 2 | 581082968 | 561146581792 | 965.690982 |

The ratio is 1.039099729. Both active native programs are cil_from_contai,
IDs 277 and 339. Their installations are 952 bytes each, with 1392-byte original
programs (log original/native lines 997/998 and 1208/1209). The log records 64
native installations and 40 successful program-array updates.

The existing references remain QEMU May 29/30 3.837 and AWS June 4.581
(../../arm64-stats-20261201/summary.tsv). historical-counters.tsv transcribes
the eight contributing run JSONs, preserving run IDs, program IDs and raw counts.
Run19 remains 1.059, 1010.0/954.2 ns, 2/2 active programs, as recorded in
../../arm64-spark-run19-20261202/numbers.md.

Before/after this task: Cilium objects 8/8, manifest entries 85/85, active programs
2 eBPF and 2 native / 2 eBPF and 2 native, native installations 64/64.
All other applications are unchanged. This task performed zero timing runs,
guest runs and verifier loads, and changed zero production lines.

## Configuration, object and manifest correspondence

object-options.tsv records each object-specific Makefile assignment at both
source commits. lxc-options.tsv expands the two LXC assignments without running
make. The principal LXC differences are:

| define | historical recipe bd6fae74be | root i recipe 5aac302f8b |
|---|---|---|
| MONITOR_AGGREGATION | 3 | 0 |
| CT_REPORT_FLAGS | 0x0002 | 0x0007 |
| POLICY_AUDIT_MODE | absent | 1 |
| ENABLE_DSR / ENABLE_DSR_ICMP_ERRORS / ENABLE_DSR_BYUSER | 1 | absent |
| ENABLE_NODEPORT_ACCELERATION / ENABLE_HOST_ROUTING / ENABLE_HOST_FIREWALL | 1 | absent |
| ENCAP_IFINDEX | 1 | absent |

IPv4, routing, masquerade, nodeport, verdict notifications and
SERVICE_NO_BACKEND_RESPONSE are present in both LXC assignments.

| object | option assignment, historical -> root i | executable bytes, historical -> root i | manifest entries, historical -> root i |
|---|---|---:|---:|
| bpf_lxc | MAX_LXC -> AGENT_LXC | 74912 -> 64180 | 19 -> 18 |
| bpf_host | MAX_HOST -> AGENT_HOST | 63576 -> 59000 | 31 -> 29 |
| bpf_xdp | MAX_XDP -> AGENT_XDP | 21996 -> 18876 | 6 -> 5 |
| bpf_overlay | MAX_OVERLAY -> MAX_OVERLAY | 42056 -> 40012 | 11 -> 11 |
| bpf_sock | MAX_LB -> MAX_LB | 10076 -> 9228 | 9 -> 9 |
| bpf_wireguard | MAX_WIREGUARD -> MAX_WIREGUARD | 38600 -> 36460 | 11 -> 11 |
| bpf_alignchecker | SIMPLE -> SIMPLE | 3488 -> 3196 | 0 -> 0 |
| cilium_placeholders | placeholder entries | 24 -> 24 | 2 -> 2 |

These are pre-load P bytes. Identically named MAX assignments also include root
i's added POLICY_AUDIT_MODE; helper representation and architectural flags differ
between the two builds.

manifest-entries.tsv records every one of the 89 distinct manifest selectors
one by one, including explicit symbols, prefixes, program names and presence.
All 85 current selectors have a corresponding function. The four older-only
selectors are tail_nodeport_ipv4_dsr: bpf_host with cilium_calls_ho and
cilium_calls_ne, bpf_lxc with cilium_calls_0, and bpf_xdp. Their functions
are absent from the current objects, consistent with ENABLE_DSR being absent.
The manifest difference is fully accounted for by those four selectors.

## Entry and tail instructions

At the pinned computational sources, bpf_lxc.c:1816 calls
send_trace_notify(TRACE_FROM_LXC, ...). lib/trace.h:181-204 suppresses receive
trace points at aggregation >=1 and suppresses zero-monitor traces at >=3.
At aggregation 0 the function proceeds to rate-limit/capture/message construction
and ctx_event_output (trace.h:210-258). Disabling the userspace monitor does
not remove this datapath code: the runner uses --enable-monitor=false,
--enable-hubble=false and --policy-audit-mode=true
(runner/libs/app_runners/cilium.py:309-313).

The six extra pre-load entry helper sites are two map lookups, two map updates,
one ktime query and one perf-event output. The rate-limit portion depends on
frozen configuration values. entry-excerpts.txt retains the instruction window
around the event call; lxc-call-sites.tsv gives all named/indirect call offsets.

| entry helper | historical-source immediate sites | run17 named sites |
|---|---:|---:|
| map_lookup_elem (1) | 4 | 6 |
| map_update_elem (2) | 1 | 3 |
| ktime_get_ns (5) | 0 | 1 |
| perf_event_output (25) | 0 | 1 |
| tail_call (12) | 3 | 3 |
| skb_load_bytes (26) | 9 | 9 |
| skb_pull_data (39) | 2 | 2 |

CT_REPORT_FLAGS changes the mask applied to TCP flags in
lib/conntrack.h:172-175,217-230, which controls the seen-flags/report update and
returned monitor length. POLICY_AUDIT_MODE retains the audit branches at
lib/policy.h:400-405,461-466. These are separate settings; the retained counters
do not assign time or execution frequency to their individual branches.

functions.tsv covers 191 function symbols across the 16 inspected objects.
The following LXC entry and tail inputs connect to the runtime records:

| function | historical bytes -> run17 bytes | historical indirect -> run17 named call sites | historical stack accesses -> run17 |
|---|---:|---:|---:|
| cil_from_container | 1196 -> 1712 | 19 -> 25 | 28 -> 48 |
| tail_handle_ipv4 | 4768 -> 4488 | 58 -> 58 | 156 -> 156 |
| tail_ipv4_ct_egress | 5456 -> 5000 | 52 -> 49 | 56 -> 55 |
| tail_handle_ipv4_cont | 10392 -> 6492 | 111 -> 77 | 464 -> 296 |
| tail_ipv4_to_endpoint | 6116 -> 5552 | 58 -> 53 | 305 -> 247 |
| tail_ipv4_policy | 6472 -> 5476 | 69 -> 59 | 304 -> 252 |

Current CT-egress has six ordered LSE instructions, compared with twelve
exclusive load/store instructions in the historical-source function; current
policy has four versus eight. The entry has neither. These static sites retain
their original ordering.

numeric-helper-sites.tsv records all 867 older LXC indirect calls, with an
nearest preceding immediate definition recovered for 860. The scan stops at
a branch or call; it does not perform global dataflow analysis.
The seven remaining sites retain their offsets and unresolved IDs.
The entry's 19 sites all resolve. Function-wide static call counts describe
pre-load code; they are separate from calls executed after context/frozen-data LTO.

## Actual tail-map records

installations.tsv pairs each original/native log record by pid/tid and lists
all matching manifest candidates. tail-updates.tsv joins the successful
program-array updates to native IDs. Two maps share the printed name
cilium_calls_02; their FDs distinguish them.

| map FD | key 7: handle_ipv4 | key 30: CT egress | key 26: handle_ipv4_cont | key 13: to_endpoint | key 11: policy |
|---|---:|---:|---:|---:|---:|
| 148 | 281 | 285 | 259 | 289 | 297 |
| 183 | 311 | 351 | 319 | 347 | 305 |

The columns are resolved by lib/tailcall.h:51,61,65,78,82 and the declaration
macros in bpf_lxc.c. Updates for FD 148 are log lines 1056-1074; FD 183,
1252-1270. Both entry records and these map updates occur on tid 2052.
This identifies the installed tail targets; the log does not retain packet-by-
packet traversal. Tail-call time is charged to the directly invoked entry,
so the two active entry counters include their executed tails.

## What root i-prev2 compared

../../arm64-root-i-prev2-20261202/ retains the build recipe, header provenance,
hashes and link receipts. It rebuilt historical C files with root i's recipe.
Cilium's computational C and non-helper headers already match the old revision;
the retained current helper declarations and skb layout, agent options, +lse
and reserved x26 stay in that reconstruction. The retained Cilium receipt has
8 objects, 85 manifest entries, zero BLR and 3007 CALL26 relocations, with 85/85
manifest links passing. The earlier source set has 89 entries and 3161 BLR.
Thus run19 did not reinstate the historical MAX_LXC settings or the old headers.

The old skb compatibility header places cb at offset 40; root i's
include/linux/bpf.h:6087-6094,6140 adds eight bytes of qdisc-cb padding and
asserts offset 48. The source diff pins this ABI change; this receipt assigns
no measured time to it. The root i-prev2 directory named in its receipt is
currently absent at /workspaces/kprog-raw/arm64-root-i-prev2-20261202;
its committed hashes and build/link records remain present.

## Remaining material and optimization target

The read run17 JSON and shim log retain counters, IDs, installed sizes, map
updates and source-bytecode hashes. They do not contain final native blobs,
complete link plans, resolved helper target lists or the frozen configuration
values used at each install. The inspected historical details directories contain
the apps, progress and result records; installed code and generated agent
configuration were not located there. The December reconstruction supplies
pre-load objects with its own provenance. These boundaries prevent a final-
instruction or per-call nanosecond attribution.

A concrete follow-up static target is the required trace-output path and its
surviving map/ktime/helper calls after LTO. The design permits ordinary compiler
flags and semantics-preserving LTO (kprog/docs/design.md:133-143). Root i's
linker already inlines eligible array/per-CPU-array lookups and tail calls and
binds named helper calls; ordinary remaining helper calls materialize an address
then BLR (native_link/src/main.rs at 5aac302f8b, arm64_helper_call_sequence).
A measured speedup or a particular redundant final call cannot be established
without the missing installed-code/link-plan material. Suppressing required
notifications, changing audit behavior, or restoring old skb offsets changes
the program and is outside that optimization target.

The performance freeze continues. No production edit or executable benchmark
step is proposed by this receipt. The read-only audit completed on CPUs 8-9
using ELF/disassembly inspection and retained records.
