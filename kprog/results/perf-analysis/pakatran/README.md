# arm64 Katran offline analysis, 2026-12-02

Two concrete optimization limits are located in the pinned linker: its IR
re-emission receives only LPM map-type facts, and its machine-code binding
meets map identities by exact name. The retained P has an inner-LRU versus
fallback-LRU merge that loses that exact identity. Common map-shape facts
could support specialization while retaining P's selected map pointer.
The final re-emitted proof and installed code are absent from the inspected
run artifacts, so the input offsets below are optimization candidates;
the records do not establish their final call sequences or nanosecond cost.

## Numbers and counts retained

| Record | Run / source | Ratio (eBPF/native per call) | Active programs eBPF/native |
|---|---|---:|---:|
| Reported arm64 Katran | AWS June pooled, three runs in `../../arm64-stats-20261201/stats.tsv` | 1.098 | As recorded in the source runs |
| Spark run17 | `arm64_qemu_corpus_19700101_000002_178698` | 0.981397279339 | 1/1 |

Run17's baseline program 9 has 1,342,536,591 calls and 217,908,309,888 ns;
its native program 16 has 1,370,803,601 calls and 226,713,847,840 ns.
Those give 162.3108907040583 and 165.3875490804171 ns/call respectively.
The post-load log has one native installation and one replacement, with
`jited_len=9952` for native and 14440 for its paired original. The separate
baseline snapshot records 14456 bytes. The app records `status=ok`.

Katran before/after this analysis: one active baseline program / one active
native program -> one / one; one native installation -> one; three manifest
entries -> three. The reported 1.098 and run17 0.981397279339 remain unchanged.
New timing runs, guest starts and stock-verifier loads: zero. No new verifier
acceptance/refusal count was produced. Other applications were not analyzed.

The task's 1.113 floor is the x86 stats-off reference described in
`../../compare-0529-20261115/README.md` and the repository `CLAUDE.md` performance
floor. Its metric and architecture differ from the arm64 stats-on per-call
series above. All three numbers retain their original source and meaning.

## Artifact identity and input calls

`audit.py` reads the existing files and ELF metadata, checks their hashes and
writes `audit.json`. Run with:

```sh
taskset -c 18 python3 kprog/results/perf-analysis/pakatran/audit.py < /dev/null
```

All five retained Katran object/manifest files, the context-LTO compiler,
the native-link binary and loader match root i's build receipt
`../../bench-path-diff-20261201/root-i-build/result.json`. The two run17 raw
files match `../../arm64-slow-attribution-20261202/sources.tsv`.
Source references below are pinned to root i's source commit
`5aac302f8b5727f564252445d048fffe06724447`; `audit.json` records their hashes
and source anchors. The loader hash is `691b851b2ffe94fa36a243387b01454c71aa88c1db7155790c6e80ada5fd1715`,
and native-link is `ee0b05a27c8c07fd021d2266ff91608ebb940c424cf5b508a3b499886d8d166d`.

`balancer.native.o` hash is
`1606bb6f036869afb4e30e413bc7d4e2cca84df8323af68e66cbbf1da97966a3`.
Its `balancer_ingress` input starts at .text+0x150, is 7108 bytes / 1777
instructions and has 215 stack-access instructions and zero atomics.
The complete helper-site offsets are in `audit.json` and the existing
`../../arm64-slow-attribution-20261202/hot-relocations.tsv`.

| Input external CALL26 target | Static sites |
|---|---:|
| bpf_map_lookup_elem | 66 |
| bpf_get_smp_processor_id | 2 |
| bpf_ktime_get_ns | 8 |
| bpf_map_update_elem | 4 |
| bpf_xdp_adjust_head | 4 |
| Total | 84 |

There are also three local CALL26 sites. These are static sites across the
entry's branches, not calls per packet. The retained comparison input built
from May/June sources plus `-ffixed-x26` has 7396 entry bytes, 82 BLR sites,
three local calls and zero atomics (`../../arm64-slow-attribution-20261202/hot-code.tsv`).
That comparison object was built later; it is not an installed-code dump of
the original May/June runs.

## Input-level binding loss and optimization

These are .text addresses in the retained run17 disassembly
`../../arm64-slow-attribution-20261202/disassembly/katran-balancer_ingress-run17.txt`.
Subtract 0x150 for the entry-relative offsets used by `hot-relocations.tsv`.

| Input address | Operation / binding |
|---|---|
| 0x5f8 | lookup of `lru_mapping` |
| 0x5fc | `mov x20,x0`, retaining the returned inner-map pointer |
| 0x600 | `cbnz x0,0x634`, taking the successful inner-map path |
| 0x630 | fallthrough path loads `fallback_cache` into x20 |
| 0x634 | join of inner-map and fallback-map paths |
| 0xd68 / 0xd6c | `mov x0,x20`; `bpf_map_lookup_elem` (entry offset 0xc1c) |
| 0x1124 / 0x1130 | `mov x0,x20`; `bpf_map_update_elem` (entry offset 0xfe0) |

The source choice is `vendor/bpf/katran/katran/lib/bpf/balancer.c:839-850`;
`connection_table_lookup` calls `bpf_map_lookup_elem(lru_map,...)` at line 185.
The declared inner and fallback maps are LRU hashes
(`balancer_maps.h:43-73`). The run17 map-create log records `fallback_cache`
as type 9, key 40, value 16, max 1000; the earlier `katran_lru0` creation is
type 9, key 40, value 16, max 1024. The log does not record all outer-map
population operations or inner-template fields.

In `native_link/src/main.rs:2025-2083`, `arm64_map_facts` meets incoming
register identities by exact string equality. An inner lookup can produce
`lru_mapping#inner` (lines 2448-2455), while the fallback path produces
`fallback_cache`. Their meet at 0x634 cannot retain either exact name.
This also holds if the inner-template name is absent from the live plan.
At the later lookup, selection of a map-specific form requires a known name
in x0 (lines 2437-2445); without one, lines 2490-2498 choose the generic helper.
Updates likewise require a named `<helper>@<map>` binding (lines 377-390).
This identifies a missed specialization if this input merge survives the
linker's IR re-emission. Its survival and exact final offsets require the
missing optimized proof. The input disassembly alone does not establish
which generic lookups were installed or executed.

The generic helper dispatches via `map->ops->map_lookup_elem`; updates use
`map->ops->map_update_elem` (`vendor/linux-framework/kernel/bpf/helpers.c:44-47,59-63`
at submodule commit `7647a62dea39f0515785a55c1afd64ba8b1456bf`, the root i
submodule revision). The current known-LRU lowering already calls the
hash lookup and maintains the LRU reference bit and value offset
(`main.rs:1570-1620`; the kernel counterpart is
`kernel/bpf/hashtab.c:812-835`).

A follow-up LTO change can retain the common lookup/update shape when
incoming map identities differ but their actual loaded type, key/value
layout, target and required postprocessing agree. It must keep the runtime
map pointer selected by P. This could remove generic dispatch at surviving
merges of this form without changing the fallback policy or LRU reference-bit
semantics. The exact live shapes are needed to select a shared form; the
retained records do not establish the site's executed frequency or speedup.

## Other concrete LTO and compile settings

At machine linking, known named arrays/per-CPU arrays/arrays of maps use
`build_arm64_array_lookup` (`main.rs:1515-1567`); known hashes/LRU hashes use
their selected target and postprocessing (lines 2437-2505). The loader
publishes both named maps and inner templates in the plan
(`native_loader_link_schema.hpp:193-253`). Adding array inlining again would
not address the name loss above.

There is a separate fixed-key opportunity at the first lookup: input
0x17c-0x194 materializes key 528, spills it to `[sp,#0x14]`, obtains `stats`,
and calls lookup; 0x198 checks the result for null. The recorded `stats` map
is a per-CPU array with max 1024 and value size 16. Existing native array
lowering still loads the key, compares it with max_entries and branches to
null; it does not propagate the caller's fixed key through that sequence.
Load-time whole-program LTO could specialize this in-range key and eliminate
key spill/reload, bounds branches and caller null branches that survive
re-emission, using the bound map shape. This is an unimplemented static candidate with no measured timing result.

Ordinary remaining helper calls emit 1-4 MOVZ/MOVN/MOVK instructions into x10
followed by BLR (`main.rs:1400-1449`). The two CPU-ID sites have the existing
two-instruction MRS/load lowering (lines 1453-1471). The eight ktime sites and
four XDP-adjust-head sites have no arm64 inline case in this branch. The
exact installed sequence lengths depend on the live helper addresses.
Direct BL needs the final allocation address and branch reach; the arm64
upload target has `relocs_path_fmt=nullptr` (`native_loader.cpp:256`). The
retained record supplies no linker-only direct-BL replacement for this
transport.

The embedded compiler command records generic AArch64 with +lse,
`-mtune=neoverse-n1`, reserved x26, no outlined atomics and no sibling-call
optimization. Run17 used the Spark Cortex-X925 cluster according to its
retained launch description. CPU tuning is a concrete generation setting to
inspect in future authorized compiler work, with no measured benefit here.
LSE changes do not address this entry's zero-atomic input.

## Exact path and missing run material

Run17 used the ordinary post-load path. At the pinned source,
`native_loader.cpp:3419-3479` resolves the manifest and companion bindings,
then links the selected P with `load_or_link_native_blob`. The entry unsets
`BPFREJIT_NATIVE_LOADER_REQUIRE_BOUND_PROOF` (`one-image-arm64/Makefile:95`).
The separate checked-loader context-LTO call is x86-only
(`native_loader_trusted.cpp:3218-3270`), but it is not the only IR entry.

**The ordinary native-link kernel stage re-emits XDP frontend IR.**
`main.rs:437-453` calls `frozen_ir::specialize`; `frozen_ir.rs:32-43` selects
kernel mode with embedded IR when prog_type is 6, even with no frozen values
or LPM maps. The loader supplies `__native_prog_type` from the loaded program
(`native_loader_link_schema.hpp:89`). Proof extraction preserves `.llvmbc`
(`main.rs:548-553,836-839`), present in the retained Katran object.
`frozen_ir.rs:66-76` invokes the arm64 context compiler with that IR, kernel
BTF, program type and frozen values; it then extracts a fresh proof and
returns it to machine linking. The retained compiler hash
`342290b79f02073725528ddb17ef4c8a67afa8e2b7206eac41ac8f63ded22c42`
also matches root i's build receipt.

At this IR boundary, the `map_types` collection includes only LPM maps
(`frozen_ir.rs:32-35`). Array and LRU shape facts available in the loader's
live map plan do not reach `lowerMapLookups` through this argument. This is
a specific place to carry common LRU/array types into whole-program LTO,
then expose the map bodies to the existing O3 optimization. Both IR passes
and native code generation already use the O3/aggressive policy
(`perf_context_lto.cpp:41-43,478,582-585`).

Consequently, the retained 7108-byte function and its offsets are pre-LTO
input, while the 9952 installed bytes describe the final linked program.
The missing re-emitted proof is needed to identify final call/lookup sites.
P's input call counts cannot be used as installed or executed call counts.

The loader writes intermediate/final templates under
`/tmp/native_kernel_link_cache` (`native_loader.cpp:451,3100-3255`), and the
live plan is `<base>.link-plan.json` (`native_loader_link_plan.hpp:124`).
The guest entry mounts `/tmp` as tmpfs (`one-image-arm64/Makefile:93`).
The retained app JSON and shim log contain program counters, map-create
records, installed lengths and code addresses; they contain no final blob,
complete link plan, optimized proof, installed disassembly or per-site execution counts.
The linker saves the optimized proof as `<output stem>.frozen.proof.o`
(`frozen_ir.rs:115-119`), alongside the blob in that guest cache.
The Workspace root's backing `/tmp` is empty. Its `post-b-cache` belongs to
the separate verification path and does not supply this run's native-link
plan. This receipt makes no claim that other uninspected host archives were
searched or that the missing bytes can be reconstructed from installed length.

The next useful work under the performance freeze is to recover an existing
run17 native-link cache, frozen proof or installed-code archive if one exists outside these
retained materials. The named map-shape propagation and fixed-key LTO
candidates are ready for a future authorized production task. The design
sentence governing them is `kprog/docs/design.md`: after checking the same P,
LTO binds/inlines maps and helpers and performs whole-program optimization
while preserving semantics. This task changed production lines: 0; added
tests: 0. Only this receipt and its read-only analysis were added.
