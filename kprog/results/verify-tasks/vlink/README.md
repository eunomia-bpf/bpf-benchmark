# Shared verifier-shaping stage inventory

Inventory source: `9f8266388d`, before this session's refactor. Line numbers below refer to that commit. Passes: **1** memory access typing, **2** source ranges/provenance, **3** private frames/tags, **4** bounded loops, **5** calls/returns. A piece can serve several passes. The programs column names retained refusal examples or the applicable request population; it does not attribute an acceptance change to an individual piece.

The stage's entry is `kprog/verifier_shaping.py:shape_program`. Both ISA specializers route their completed frontend through the same memory-typing and frame-allocation entry. The native compiler continues to consume its original frontend. This first step moves orchestration; the implementations inventoried below remain at their named locations for subsequent pass migrations. The two former ISA-specific backend orchestration functions are removed.

## Existing shaping pieces

All paths in the first column are relative to `kprog/`.

| File:line and piece | Representation and checker refusal served | Pass | ISA | Request population / retained examples |
|---|---|---|---|---|
| x86/micro-prog/generate_micro_sim_proofs.py:306,332,515 | Normalize linked entry exits; encode native memory/operand widths and relocation-backed addresses rather than inferred scalar addresses | 1,5 | x86 | All x86 requests; scalar-address cohort in xexload |
| x86/micro-prog/generate_micro_sim_proofs.py:1119,1159,1441,1474 | Select the contract's specialized opcode/helper body with the decoded constant operands | 1,2,5 | x86 | All x86 requests |
| x86/micro-prog/generate_micro_sim_proofs.py:1203 | Fixed-point indirect-target provenance over registers and exact stack copies, with frame/call invalidation | 2,5 | x86 | Indirect calls, code/return tags; xframe3 cohort |
| x86/micro-prog/generate_micro_sim_proofs.py:1402 | Recover existing fixed-count operations for specialized statements | 2,4 | x86 | Fixed-count copy/scan instructions |
| x86/micro-prog/generate_micro_sim_proofs.py:1483,1517,1703 | Emit typed indirect dispatch, linked branches, call/return transfers and subroutine bodies | 5 | x86 | Code-tag/callee programs; return-tag regressions named in prompt |
| x86/micro-prog/generate_micro_sim_proofs.py:1729 | Read immutable relocated data using its actual bytes, offset and width | 1,2 | x86 | Read-only data/table users |
| x86/micro-prog/generate_micro_sim_proofs.py:1785,1826 | Bind native map/data symbols to their exact existing addresses and section/context | 1 | x86 | Map/ctx requests; post-nviD7W |
| x86/micro-prog/generate_micro_sim_proofs.py:1878,1940 | Use check_definedness stack extent, read set and return sites to declare only needed pointer cells and storage | 3,5 | x86 | Frame cohort xframe3, post-039emL |
| arm64/micro-prog/generate_micro_sim_proofs.py:367,402 | Normalize native aliases and encode memory widths, indexed modes, relocations, and condition operations | 1,2 | arm64 | All arm64 requests |
| arm64/micro-prog/generate_micro_sim_proofs.py:633,777,818,838 | Propagate direct/indirect targets and return contexts; render legal target dispatch | 2,5 | arm64 | afuncm2 and indirect/callee requests |
| arm64/micro-prog/generate_micro_sim_proofs.py:919,1045 | Recover entry and joined SKB head-length predicates with data provenance and predecessor coverage | 2 | arm64 | Packet range cohorts; atrrange20 |
| arm64/micro-prog/generate_micro_sim_proofs.py:1217,1240 | Bind section, native map/data identities and direct-value offsets exactly once | 1 | arm64 | All arm64 requests; post-eXO3yL |
| arm64/micro-prog/generate_micro_sim_proofs.py:1261,1282,1310 | collect_layout plus color_stack_words, helper-alias classification, read-set pruning and dense payload cells | 3,5 | arm64 | aframe15; return/MAP_VALUE tag cohorts |
| arm64/micro-prog/generate_micro_sim_proofs.py:1415 | Emit the existing successful headlen guard on the same packet value used by the later read | 2 | arm64 | TC/cgroup packet programs |
| arm64/micro-prog/generate_micro_sim_proofs.py:1499 | Express halfword slice comparison as its equivalent bound on the UXTH address operand | 2 | arm64 | atrrange20 halfword/map-offset class |
| arm64/micro-prog/generate_micro_sim_proofs.py:1554 | Preserve conditional select's existing scalar comparison/range | 2 | arm64 | CSEL/CINC cohort; azcopy3 post-Z9ztjU and post-EeZd6b |
| arm64/micro-prog/generate_micro_sim_proofs.py:1570,1604,1620 | Render bounded byte copies with the original counter, bound, helper path and exit flags | 4 | arm64 | atrlimit15 post-BYpc61/post-JKA8lH; atetcopy20 |
| x86/whole_word_spills.py:13,17,35,48 | Physical MIR use/def and successor liveness; remove dead pure frame-address computations | 3 | both (x86 full policy) | Large private-frame requests |
| x86/whole_word_spills.py:78,82 | Pack eligible scalar u32 spill pairs into whole words, preserve live scratch, initialize private storage | 3 | x86 | Frame and partial-spill refusal class |
| x86/whole_word_spills.py:201,250 | Prove local zero upper halves before narrowing scalar storage | 3 | x86 | Scalar spill/frame requests |
| x86/whole_word_spills.py:286 | Invert a loop-exit branch and swap its jump destinations using the same predicate | 4 | both | Loop-analysis class; post-FxkVRC, post-VDKo39 |
| x86/whole_word_spills.py:345 | Apply layout, dead-address removal, scalar narrowing and scalar-pair packing in existing order, with report | 3,4 | x86 | All x86 backend requests |
| arm64/trusted_specializer.py:32,48,118 | Compile optimized frontend, shared packet IR, pre-PEI MIR, loop layout and stock llc; broker records outputs | 1,3,4 | arm64 | All arm64 requests; post-80LhYn/post-qTbiH5 sample |
| x86/trusted_specializer.py:80,88,96 | Compile completed frontend through packet IR and physical MIR packing before llc | 1,3 | x86 | All x86 requests; post-I3MIQ9/post-YMlBT1 sample |
| x86/packet_bounds_ir.cpp:37,50 | Select actual private-arena type; restore extern map debug types for BTF opening | 1,3 | both | Map/stack users; map metadata opening class |
| x86/packet_bounds_ir.cpp:71,77,93 | Recognize tied identities, remove empty memory-only barriers and describe known helper memory effects | 1,3,5 | both | Map key/probe-read/private-frame users |
| x86/packet_bounds_ir.cpp:139 | Canonicalize null/sign tests of unchanged Linux map lookup results | 1,2 | both | Map lookup null/provenance class |
| x86/packet_bounds_ir.cpp:180 | Normalize only the interpreter-private volatile arena for ordinary scalar replacement | 3 | both | Frame-pressure class |
| x86/packet_bounds_ir.cpp:210,247 | Propagate constant identities and retain concrete live integer identity bits | 2,3 | both | Scalar/range and private-state users |
| x86/packet_bounds_ir.cpp:269,293 | Track pointer-derived bits; keep differences on their original CFG path and recover identical-base offsets | 1,2 | both | aptradd arena-address class; OTel stack/scalar arithmetic |
| x86/packet_bounds_ir.cpp:351 | Expand contiguous high-mask comparisons to equivalent bounds on the consumed low-bit window | 2 | both | Halfword/masked map offsets |
| x86/packet_bounds_ir.cpp:396 | Expose each operand's existing high-word predicate from an OR comparison | 2 | both | Cilium division/high-word class |
| x86/packet_bounds_ir.cpp:461 | Existing stack-pointer subtraction representation and nested scalar arithmetic normalization | 1,2 | both | OTel stack/scalar subtraction; inspect source contract during migration |
| x86/packet_bounds_ir.cpp:700,719,724 | Trace identity/freeze/context origins and exact field offsets | 1,2 | both | Context and packet endpoint recognition |
| x86/packet_bounds_ir.cpp:779,815,846 | Recognize CB stores/reads and prove no intervening mutation before reusing captured headlen | 1,2 | both | SKB packet class |
| x86/packet_bounds_ir.cpp:927,952 | Recognize masked headlen and canonicalize fresh data+headlen to packet end | 2 | both | Packet-end/range class |
| x86/packet_bounds_ir.cpp:985 | Reuse equal packet data values while retaining actual reads and intervening-write rules | 1,2 | both | Lost packet-register bound class |
| x86/packet_bounds_ir.cpp:1020,1058,1070 | Express physical TC class/queue fields through public accessors and preserve fixed ctx displacement | 1 | both | Modified ctx/invalid context field class; post-hA2pHC/post-MYuEid |
| x86/packet_bounds_ir.cpp:1103,1125 | Drop unused private choices and debug-variable updates while retaining actual instruction/type metadata | 3 | both | Large specialized frontends |
| x86/packet_bounds_ir.cpp:1140,1174,1185,1197 | Fold equality-edge values and carry exact scalar guard projections across opaque identities | 2 | both | Lost scalar range/conditional path class |
| x86/packet_bounds_ir.cpp:1259,1288 | Order original branch guards and expose implied packet pointer bounds, then canonicalize pointers/masks | 2 | both | Packet/map ranges; original predicate and effects remain represented |
| x86/compile_sim_ir.cpp:41 | Translate the simulator's known memory assembly templates into native operations | boundary with 1 | both | Checked-native compilation, after B acceptance |
| x86/compile_sim_ir.cpp:111,121,152 | Native private-stack normalization and freezing unspecified input values | boundary with 3 | both | Checked-native compilation; original frontend input |
| x86/compile_sim_ir.cpp:172 | Resolve actual helper names/map capability calls, native target layout and helper list | boundary with 5 | both | Checked-native LTO; stays downstream of verification |
| x86/bpf_callee_ir.cpp:17 | Canonical BPF callee lowering: five incoming ABI arguments, preoptimization entry setup, unaligned accesses, LLVM metadata | 1,5 | both native compilation consumers | BPF subprogram/helper bodies |
| x86/x86_sim_local_bpf.h:179,338,350,356,405,421 | Separate bytes/pointer representatives; nibble-packed tags updated by whole-word stores; typed cell save/read/erase | 1,3 | x86 | MAP_VALUE/CODE tags, partial spills, xframe3 |
| x86/x86_sim_local_bpf.h:441,449,603,616,633,648 | Call-frame cell rules, register tags, exact XDP/SKB/raw entry context and stack representative | 1,3,5 | x86 | Context/return/frame classes |
| x86/x86_sim_local_bpf.h:881,916,927,951,961 | Private stack byte access, release/lifetime observations and saved scalar/pointer recovery | 1,3 | x86 | Stack lifetime, scalar restoration, frame class |
| x86/x86_sim_local_bpf.h:1028,1040,1065,1097,1103 | Helper ctx pointers, tagged memory classes, fixed-offset context access, kernel-read lowering | 1 | x86 | xexload scalar-address group; 210 retained refusals, 168 memory-to-GPR reads |
| x86/x86_sim_local_bpf.h:1350,1381,1437,1446,1502,1518,1561 | Memory source/destination selection, XDP/SKB data fields, bytewise CB access and tag-aware memory dispatch | 1,2 | x86 | Packet, ctx, map-value and scalar-address classes |
| x86/x86_sim_local_bpf.h:2706 | Specialized copy/memory call path with actual operands and bounds | 4,5 | x86 | Copy/call users; xfacomplex8 post-0s9h2j/post-5K7kE9 remain refused |
| x86/x86_sim_local_bpf.h:4082,4132,4139,4398 | Helper argument/result classes and existing constant helper dispatch | 1,5 | x86 | Scalar/pointer-result and helper ctx classes |
| x86/x86_sim_local_bpf.h:4618,4630,4632,4634,4641 | Exit, whole-word return payload/tag stack updates, native call/return dispatch | 3,5 | x86 | Return-tag and callee-frame users |
| arm64/arm64_sim_local_bpf.h:131,155,162,165 | Distinct ABI/packet/stack/map/return tags and width-aware load/pair-load routing | 1,5 | arm64 | RETURN/MAP_VALUE preservation, afuncm2 |
| arm64/arm64_sim_local_bpf.h:197,209,227,249 | Native read-fault outcomes and bounded byte-copy subprogram with destination extent | 1,4 | arm64 | Scalar kernel-read/copy class; azcopy3/atetcopy20 |
| arm64/arm64_sim_local_bpf.h:304,321,334,339,343,356,382 | Whole-word tag updates; separate architectural bytes, colored pointer representatives and compact payload | 1,3 | arm64 | aframe15 and db3677492b return/map-value cohort |
| arm64/arm64_sim_local_bpf.h:425,448,464,480,494,508,529 | Exact entry ctx and stable stack/return coordinate materialization | 1,5 | arm64 | ctx, arena arithmetic and return class; aptradd |
| arm64/arm64_sim_local_bpf.h:550,604,621,624,644 | Raw/typed register reads and width-specific writes preserving pointer kind | 1,2 | arm64 | ALU pointer provenance and masked slice class |
| arm64/arm64_sim_local_bpf.h:933,986,1009,1106,1121 | Stack load/tag restoration and helper pointer/context arguments | 1,3,5 | arm64 | Scalar/ctx helper and callee-frame class |
| arm64/arm64_sim_local_bpf.h:1171,1177,1218,1245,1467,1543,1559,1580,1636,1654,1680 | Native addressing/pre-post updates; typed memory dispatch; read tags/payload; matching store metadata | 1,2 | arm64 | Packet/map/stack/kernel memory; aptradd |
| arm64/arm64_sim_local_bpf.h:1719,1819,2095 | Vector/pair/load instruction representations and width/tag preservation | 1,3 | arm64 | Pair-copy and pointer-spill class |
| arm64/arm64_sim_local_bpf.h:2388,2470,2578,2585,2853 | Copy/helper memory-tag transfer, caller clobbers, typed results and bpf_loop boundary | 1,4,5 | arm64 | Copy/loop/helper cohorts |
| arm64/arm64_sim_local_bpf.h:2953,3127,3133,3139 | Exit, link register RETURN tag, direct call and tag-aware return cases | 3,5 | arm64 | afuncm2 and return metadata class |

The stack analyses imported by the generators remain ISA frontends: x86 `x86_abi.check_definedness`, arm64 `arm64_abi.collect_layout` and `arm64_abi.color_stack_words`. Their results must be carried to the common stage before their corresponding source rendering can be deleted. `compile_sim_ir.cpp` consumes the unshaped frontend only after stock acceptance; it is a downstream semantic boundary, not a second B shaping path.

## Migration order

1. **This step:** one common entry for the existing IR memory pipeline and pre-PEI frame pipeline, retaining exact ISA flags, pass order, broker transport, intermediate names and reports. Compare 10 x86 and 10 arm64 complete B objects before further transformation changes.
2. **Pass 1 implementation:** extract memory-class operations and map/context/helper provenance from the shared IR tool, with the corresponding ISA header operations feeding the same provenance. Reconcile xexload's recorded native fault-recovery evidence before changing a kernel-memory read. Unknown or nonrepresentable accesses retain their real refusal. Delete each moved implementation in the same change.
3. **Pass 3 implementation:** move the existing whole-word MIR logic and then the frontend liveness/layout facts into the common frame pass; retain architecture-specific logical stack offsets and return identities. Include the RETURN/MAP_VALUE regression cohorts along with aframe15/xframe3 when moving cell/tag logic. Preserve the stock 512-byte check and actual refusals.
4. **Pass 2:** move shared range canonicalization, followed by arm64 headlen, halfword and CSEL/CINC source facts. Each emitted range must follow P's own compare/mask and current data provenance. Include atrrange20 and aptradd.
5. **Pass 4:** move loop-exit layout and native-bounded copy/scan shaping; reconcile azcopy3, atrlimit15, atetcopy20 and xfacomplex8 dispositions. Retain the source bound and the actual analysis-limit refusals where no sufficient native bound exists.
6. **Pass 5:** move helper/callee ABI adaptation and return metadata with its frontend return-target facts; include afuncm2 and return-tag cohorts. Keep post-verification native linking downstream and unchanged in scope.

For each subsequent migration, use newly generated B from the task worktree, load each selected request once, and retain its refusal/acceptance receipt. Land changed representations only when the named refusal cohort gains and no previously accepted request in its census sample is lost. Application-wide acceptance numbers remain the census's measurement.

## This step's generation and byte comparison

Production commit: `4f5d3f461ed3bd84e105f6a0ef2f79b5fd26102c`. Baseline source: `9f8266388d7db0ea95c1b0c9b70ae99e2932c2a3`. The verification tool's latest modifying commit at that source is `c6db3ef927932077af2c9cbe7b9507c483d222f9`; the tool itself is unchanged. Each gen.json names source start/end, the tracked candidate diff summary and tool binary SHA-256. The complete candidate source is the production commit and `production.patch` in the raw directory.

Twenty requests were chosen from the x86 and arm64 census request lists, covering all six applications on each ISA: one smallest recorded P per application, then the four smallest remaining P objects per ISA. `requests-x86.tsv` and `requests-arm64.tsv` retain the exact request identities and inputs. Each was generated once before and once after the routing refactor, with kprog/verify/gen.py from the vlink worktree. Both rounds generated 20/20 B, with zero generation errors; every gen.json records attempt 1. Two generation workers ran on CPUs 8-9, with the task's 6 GiB per-process virtual-memory ceiling. There were zero stock-verifier loads in this representation-preserving step.

| ISA | Application | Before generated | After generated | Byte-identical B instruction sections |
|---|---|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 |
| arm64 | tetragon | 1 | 1 | 1 |
| arm64 | tracee | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 |
| x86 | otel | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 |
| x86 | tracee | 1 | 1 | 1 |

All executable sections, relocations, symbols, map data, BTF.ext and other sections are byte-identical in all 20 pairs. Complete ELF hashes differ: only `.BTF`, `.debug_str` and `.debug_line_str` contain changed build-cache source paths. Replacing the same-length `/.build-<64 hex>-<8 temporary characters>/` component in those paths makes each entire ELF pair byte-identical. Original objects remain intact. `comparison.tsv` records both original ELF SHA-256 values and changed sections; `section-comparison.json` records executable section byte counts/digests; `metadata-comparison.json` records the normalized complete-ELF digests and exact normalization. This normalization is an offline comparison operation, not a change to generated B or its loader.

The retained verifier summaries were read first using vlog.py: post-FxkVRC refused at B49 with 720924 processed instructions (jump complexity), and post-nviD7W refused at B7749 with 1840 processed instructions (scalar memory access), in the named historical baseline run. They are retained evidence, not loads of this candidate. This step supplies generation/parity counts and no new application acceptance counts. Accepted/refused census numbers remain attributed to their original run receipts.

Python compilation of the three changed modules and git diff --check passed. A focused diff review checked unchanged compiler argv/order, pre-PEI placement, arm64 broker behavior, return reports, and the original frontend consumed by checked-native compilation. Production code is +77/-48 lines; freeze authorization is +2 lines. No test framework or fixture was added. The former x86 and arm64 backend orchestration bodies were deleted in this change. The underlying MIR and IR implementation modules remain at the locations inventoried above.

Raw data: `/workspaces/kprog-raw/vlink/{before-x86,before-arm64,after-x86,after-arm64}/`; generation logs `before.log` and `after.log`, each with rc `0 0`. The two comparison scripts, exact source patch and message, and tool-commit record are in the same directory. Compiler intermediates were removed by gen.py after each request.

## Exact next step

Start from this README's pass-1 rows, `kprog/verifier_shaping.py`, `kprog/x86/packet_bounds_ir.cpp:50`, and the recorded xexload native fault-recovery inventory. Extract the existing memory typing implementation into the shared stage while preserving each source access's actual provenance, fault behavior and refusal. Delete the moved old implementations in the same change. Use the same sample manifests as controls and extend the cohort with the named memory-typing requests, generate fresh B and load each selected request once. Then migrate the private-cell/frame implementation using the pass-3 rows and the existing RETURN/MAP_VALUE regression receipts. Passes 2, 4 and 5 remain later steps in the order above. There is no runtime blocker for this completed routing step.


## Pass 1 continuation: map provenance and immutable native loads

Production commit: `2345b1174dd80d65937e7192f6f29fe921c7aaf5`. Baseline source: `d05babcf1fcd88321628ea5456ecf4bba9e05ef9`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The shared stage now owns both ISA generators' native map identities, direct-value pointer coordinates and exact extern declarations. It also owns the existing x86 immutable-byte load rendering with the original width/offset cases and ordinary-memory branch for other accesses. The generator definitions and declaration loops moved in this change are removed. This is a source-organization step for pass 1; the IR memory implementation remains in `x86/packet_bounds_ir.cpp`.

The same twenty requests were generated once before and once after this change in the vlink2 worktree. Both rounds generated 20/20 B with zero generation errors and attempt 1 for every request. All executable sections, relocations, symbols and maps are byte-identical in all twenty pairs. BTF types are byte-identical after source-cache path normalization, and BTF function/core information is exact. Thirteen complete ELF pairs are equal after the same path normalization. Seven arm64 renderings omit one nonexecuting native-subroutine comment formerly selected through the declaration loop variable; their BTF line numbers shift by one, and DWARF line records and source checksums reflect that source change. A read-only rendering comparison against the baseline proves that the removed comment is the only C text change in each of those seven requests. The BTF audit checks each instruction-to-source-line mapping, preserving source text, column and instruction offset while accounting for exactly that one-line shift. Original ELF files and SHA-256 values remain in the raw directory; render-audit.json records the affected requests.

| ISA | Application | Before generated | After generated | Byte-identical B |
|---|---|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 |
| arm64 | tetragon | 1 | 1 | 1 |
| arm64 | tracee | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 |
| x86 | otel | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 |
| x86 | tracee | 1 | 1 | 1 |

There were zero new stock-verifier loads. Accepted/refused counts remain the census's measurements; this step reports generation and byte preservation. Two workers used CPUs 8-9 with a 3 GiB virtual-memory ceiling per process. No timing run was performed. Raw inputs, objects, gen.json receipts, logs, comparison.json and counts.tsv are in `/workspaces/kprog-raw/vlink/pass1-map-20261203/`.

The remaining IR extraction has a concrete source-identity dependency: `trusted_service.py:source_identities` explicitly names `kprog/x86/packet_bounds_ir.cpp`; its globs include `kprog/*.py` and ISA headers but omit a common top-level C++ header or source. Moving the C++ implementation to a new shared file therefore requires that file in the manifest, and the task explicitly keeps `trusted_service.py` unchanged. `tools/freeze-check` also classifies that service file as a timing path which accepts deletions only. This step uses the already manifested Python module and leaves the C++ implementation at its existing source path.

Next: resolve that source-manifest boundary before extracting the IR memory implementation; start from `trusted_service.py:source_identities`, `x86/packet_bounds_ir.cpp:50` and this inventory's pass-1 rows. Then move the existing IR memory operations with the old copies deleted, incorporate xexload2's fault-recovery lowering once it lands, and use a fresh twenty-request comparison. The full five-pass migration remains open.


## Pass 1 continuation: shared IR memory typing implementation

Production commit: `70a2f4165d1b44d40a0265cc9c41ac1b7467131b`. Generated candidate: `48cba4a38f796ea66917372c5f9889c849fc9022`. Baseline source: `5739cefd1a999ac39414e20bda520ae816fba857`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`; its source is unchanged in this step.

The manifested `x86/packet_bounds_ir.cpp` now has an explicit `verifier_shaping::shape_program` entry shared by both ISA adapters. Six existing memory-typing operations are together in `verifier_shaping::memory_access_typing`: map extern debug identities, empty compiler memory barriers, helper memory contracts, map lookup sign predicates, TC context stores and constant context loads. Their former scattered definitions are removed. `context_origin` moves with the context-load implementation. All transformation bodies, compiler arguments and operation order are preserved. The source audit reverses only function relocation, namespace qualification and the stage entry extraction and obtains the original source byte for byte. The IR source retains its existing source-manifest identity.

Both rounds generated 20/20 B with zero errors and attempt 1 for every request. All executable sections, relocations, symbols, map data and BTF.ext are byte-identical in all twenty pairs. Each complete ELF pair is equal after normalizing the same-length `/.build-<64 hex>-<8 temporary characters>/` source-cache path component in nonexecuting metadata. Original ELF bytes, hashes and per-request gen.json remain in the raw directory. The comparison records the changed sections and the native-link/packet-bounds hashes for both rounds.

| ISA | Application | Before generated | After generated | Identical B |
|---|---|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 |
| arm64 | tetragon | 1 | 1 | 1 |
| arm64 | tracee | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 |
| x86 | otel | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 |
| x86 | tracee | 1 | 1 | 1 |

There were zero new stock-verifier loads: every sample B retained its executable representation. The table reports generation and byte parity; application-wide acceptance/refusal counts remain attributed to the coordinator's census. The retained baseline summaries were read first with vlog.py: post-FxkVRC refused at B49 after 720924 processed instructions (jump complexity), and post-nviD7W refused at B7749 after 1840 processed instructions (scalar memory access). They were not loaded again.

The task used two generation workers with a 3 GiB virtual-memory ceiling per process, initially on CPUs 8-9 and then 10-11. The candidate IR tool was built inside the task worktree. The C++ build, source-preservation audit, ELF comparison and git diff --check passed. Production change: +239/-223 lines, net +16, including relocation of the existing implementations; no test code or configuration was added. Raw output: `/workspaces/kprog-raw/vlink/pass1-ir-20261203/`.

The xexload2 candidate `99d6c2d09f` was not on master when this migration was generated. Its native fault-recovery MOV-read lowering remains in its existing task and is not incorporated in this commit. Its batch generation and one-time loads continue separately.

Next: incorporate xexload2's landed recoverable-read lowering into pass 1, starting from its task receipt, `kprog/x86/micro-prog/generate_micro_sim_proofs.py` and `kprog/x86/x86_sim_inline.h`, then migrate the existing private-cell/frame logic into pass 3 using the RETURN/MAP_VALUE cohorts. Start from `kprog/verifier_shaping.py`, `kprog/x86/packet_bounds_ir.cpp:1078`, the pass-1 and pass-3 inventory above, and `kprog/results/verify-tasks/xexload2/README.md`. Passes 2, 4 and 5 and the complete five-pass census remain open. This completed source-organization step has no runtime blocker.


## Pass 1 continuation: recovered native-read candidate

Candidate `911b8ca8a20422e4189c95d96a204f91651c22dc` moves the decoded MOV recovery selection from the x86 generator into `verifier_shaping.fault_recovered_load`. The x86 binding implementation moves byte-for-byte from `x86_sim_inline.h` into the manifested ISA shaping header `x86/verifier_shaping.h`, included at the same binding scope. Both former definitions are removed. Destination RSP exclusion and the helper's RSP, absent-base and typed-base exclusions remain. Native widths, signed extension, register lanes and full destination clearing on fault remain. The stage receives decoding facts through the existing ISA frontend. Production changes are +52/-37 lines, net +15; freeze authorization is +1 line. Design.md Boundary Rules requires native memory operations and their fault behavior to be represented faithfully. P, native linking, timing, trusted service, loader and checker sources remain as at the candidate's parent.

Baseline source: `443927a4de1699f8c02c0dc85823d6f8ac60320c`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The source-body audit, Python compilation, whitespace check and commit hook passed. The helper body is byte-identical; the selection-body audit reverses only frontend qualification and returning the existing rendered line. The x86 sample generated 10/10 before and 10/10 after, with zero generation errors. All ten pairs are `same` under coordinator/tools/bsame.py; there are zero new stock-checker loads. Generation by application, before -> after: BCC 1 -> 1, Cilium 5 -> 5, Katran 1 -> 1, OTel 1 -> 1, Tetragon 1 -> 1, Tracee 1 -> 1. Acceptance and refusal counts remain the coordinator census measurements.

The arm64 baseline produced four unique B objects: BCC 1, Cilium 1, Katran 1 and OTel 1. The Katran and OTel objects are retained in attempt-1 directories. Six baseline requests and all ten candidate requests remain pending. Main baseline log progress stopped behind ordered worker results; the per-request receipts record these four outputs. A shared packet-bounds executable update triggered automatic generation retries while source HEAD stayed fixed. A private packet-bounds build from the task worktree completed, and the task's own remaining baseline processes were stopped at the short-session checkpoint; baseline-stop.json records the exact owned PIDs. Both original attempts remain on the PVC. The partial baseline and candidate records retain their own identities and are not application acceptance counts.

Historical summaries read through vlog.py: post-FxkVRC refused at B49, jump-sequence complexity, processed 720924; post-nviD7W refused at B7749, R6 scalar memory access, processed 1840. These are historical logs and were not reloaded.

The twenty-program landing condition is pending; this candidate is saved and the task worktree is dropped. Raw files: `/workspaces/kprog-raw/vlink/pass1-recovery-20261203/` (sample manifests, original attempts and objects, generation logs, partial comparison, source audit, candidate patch and commit, private compiler build log, process checkpoint and drop log). `pass1-recovery-counts.tsv` reports each application's actual before/after generated counts and byte comparisons. No timing run was performed.

Exact next step: create the next task worktree from master and inspect `pass1-recovery-candidate.patch`, `pass1-recovery-source-audit.json`, and both raw sample manifests. Complete an arm64 before/after comparison around this migration at that source, preserving the retained outputs and identities above; compare all ten new pairs with bsame.py. Keep the ten x86 pair records, and inspect intervening master changes for any affected source before reusing them. A changed B receives its one stock-checker load; a same B keeps its retained verdict. Land only when the full twenty-request condition holds, then start pass 3 from db3677492b, e844148e79 and the saved xframe8 reaching-width candidate 7d08dbade3fc5fc1d9de1c3b1caa84dba73ed9c6. Start frame work at `verifier_shaping.frame_allocation`, `x86/whole_word_spills.py`, `arm64/micro-prog/arm64_abi.py:color_stack_words`, and xframe8's receipt and candidate patch. RETURN/MAP_VALUE regression cohorts remain part of that step.


## Recovered-read migration checkpoint at current packet typing

Candidate `b1b21bee39b3732ce7dd71252fde4510a301a40d` applies the saved recovered-read migration to baseline `11d7c5421f9c83294accf26e4e160d17521c332b`. Intervening shared packet-typing changes are included in this baseline; the task built its packet-bounds executable privately before generation. Both x86 batches generated ten objects with zero generation errors, one attempt per request, and fixed source identities. All ten pairs report `same` under bsame.py. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. No checker load or timing run was performed.

X86 generation before/after and same B by application: BCC 1/1/1, Cilium 5/5/5, Katran 1/1/1, OTel 1/1/1, Tetragon 1/1/1, Tracee 1/1/1. Retained acceptance before/after in this sample: BCC 1/1, Cilium 5/5, Katran 0/0, OTel 1/1, Tetragon 0/0, Tracee 1/1. The two refusals retain their original verdicts. Arm64 requests pending: BCC 3, Cilium 2, Katran 1, OTel 1, Tetragon 1, Tracee 2. This checkpoint generated zero arm64 objects. Earlier arm64 outputs and their identities remain in the previous receipt. Pending requests are not refusals; full-application counts remain the coordinator census measurements.

The source audit confirms the decoded recovery selection and C helper body are preserved, old definitions are deleted, and RSP, typed-base, widths, lanes, sign extension and fault-clearing behavior remain. Removing the newly added x86-only function from the shared module produces the baseline module's identical Python AST, including the arm64 entry. The production candidate is +52/-37 lines, with one freeze-authorization line. Python parsing, source audit, hooks and the ten B comparisons passed. The candidate's complete committed patch has one trailing-empty-line whitespace warning in the moved header. It has no change to the helper body. Baseline verifier summaries were read first: post-FxkVRC refused at B49 after 720924 instructions for jump complexity; post-nviD7W refused at B7749 after 1840 instructions for scalar memory access.

At this checkpoint allctime4's MIR compaction is still unlanded; its independent large-program probe remains running. The twenty-program landing condition remains pending, and this production candidate is saved rather than landed. The completed x86 runs are not repeated for reconfirmation. Raw evidence, generation logs, retained B, source identities, private compiler build log, audits and drop log: `/workspaces/kprog-raw/vlink/pass1-recovery-vlink5-20261203/`. The task worktree is removed; other tasks and processes are preserved.

Exact next step: after allctime4 lands, create the next task worktree at master. Start from `pass1-recovery-vlink5-candidate.patch`, `pass1-recovery-vlink5-source-audit.json` and raw `/workspaces/kprog-raw/vlink/pass1-recovery-vlink5-20261203/{x86,arm64}.tsv`. Inspect the landed stage changes, generate ten arm64 before/after pairs around this migration using the landed compaction, compare each pair with bsame.py, and retain same B's existing verdict. Reuse the ten x86 pair records when intervening source changes preserve their comparison. Land when the full twenty-request condition holds. Then begin pass 3 at `verifier_shaping.frame_allocation`, `x86/whole_word_spills.py`, `arm64/micro-prog/arm64_abi.py:color_stack_words`, commits db3677492b and e844148e79, and saved reaching-width candidate 7d08dbade3fc5fc1d9de1c3b1caa84dba73ed9c6 with the RETURN/MAP_VALUE cohorts.


## Recovered-read migration landed with twenty same B pairs

Production commit: `c7a5d11323e392a7fcd652cc6b633a7c957a4672`. Baseline: `e5631e2336a148609390cc391f9228d88967ea61`. Generated candidate before landing: `d15b698dea3b575b7fd52e1d77a848ebd9c3ba42`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The landed production sources equal the generated candidate's production sources. The migration places decoded x86 recovered-load selection in `verifier_shaping.fault_recovered_load` and its existing binding body in `x86/verifier_shaping.h`, with both old definitions removed. It follows design.md Boundary Rules for faithful native fault behavior. Production source changes are +51/-37 lines; freeze authorization adds one line. The moved header's trailing empty line is removed.

Both new arm64 batches generated 10/10 B with zero errors, attempt 1 and fixed source identities. All ten arm64 comparisons report `same` under bsame.py. The ten x86 pairs from vlink5 also report `same`; they were compared again without generating or loading them again. The intervening-source audit proves the only shaping change since that x86 generation is the arm64-only debug-compaction call and its new implementation. The source-body audit preserves recovery selection, RSP and typed-base exclusions, native widths, sign extension, partial-register lanes and full destination clearing on faults. Removing the moved x86-only function leaves the baseline shared module's identical AST. Python parsing, whitespace, source audits and hooks passed. The task used two generation workers on CPUs 10-11, each with a 6 GiB virtual-memory ceiling and a private packet-bounds executable.

Generation/sample comparison before -> after: arm64 BCC 3 -> 3, Cilium 2 -> 2, Katran 1 -> 1, OTel 1 -> 1, Tetragon 1 -> 1, Tracee 2 -> 2; x86 retained pairs BCC 1 -> 1, Cilium 5 -> 5, Katran 1 -> 1, OTel 1 -> 1, Tetragon 1 -> 1, Tracee 1 -> 1. All twenty canonical B comparisons are equal. Retained sample acceptance before -> after: arm64 BCC 3 -> 3, Cilium 2 -> 2, Katran 1 -> 1, OTel 0 -> 0, Tetragon 0 -> 0, Tracee 2 -> 2; x86 BCC 1 -> 1, Cilium 5 -> 5, Katran 0 -> 0, OTel 1 -> 1, Tetragon 0 -> 0, Tracee 1 -> 1. These retain the manifests' prior verdicts; application-wide counts remain the coordinator census measurements. There were zero new checker loads and zero timing runs.

Historical summaries were read first through vlog.py: post-FxkVRC refused at B49, jump complexity, processed 720924; post-nviD7W refused at B7749, scalar memory access, processed 1840. These remain historical verdicts. Full generation receipts, fixed source identities, original objects, scripts, validation, comparison JSON and landing output remain in `/workspaces/kprog-raw/vlink/pass1-recovery-vlink6-20261203/`. The production commit was pushed through wt.sh land, and its task worktree was removed.

Exact next step: begin pass 3 in the next task worktree. Start from `kprog/verifier_shaping.py:frame_allocation`, `kprog/arm64/micro-prog/arm64_abi.py:color_stack_words` (line 537 at this source), its generator call at line 1440, `kprog/x86/whole_word_spills.py`, and commits db3677492b and e844148e79. Read `kprog/results/verify-tasks/xframe8/{README.md,candidate.patch,remaining-requests.tsv,layout-summary.json,refusal-excerpt.txt}` and saved candidate 7d08dbade3fc5fc1d9de1c3b1caa84dba73ed9c6 before choosing the next frame migration. Its reaching-width candidate remains unlanded and post-039emL retains its one refusal at B3860 after 2093 instructions. Migrate one existing frame component with its old definition removed, preserving the RETURN/MAP_VALUE cohorts, then generate fresh B and compare retained B before any new loads. This completed migration has no blocker. The remaining frame migration and passes 2, 4 and 5 remain open.


## Shared frame-allocation migration

Production commit: `438d65db8553658cf834d11fbb7c205883fd7bb5`. Observation-helper integration commit: `3e723019b05ad084f80e7822eb68413705807ea8`. Generated candidate: `8b97f438789493476db7874fddc9faf8f493e8f9`. Baseline: `5b78777061b14472dd168ec4956f94cc766d5f31`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The shared `verifier_shaping.py` now owns arm64 auxiliary-word liveness coloring and the existing MIR scalar-spill packing, dead-address removal, storage narrowing and loop-exit layout implementation used by x86 and arm64. Arm64 supplies its existing native accesses and words; the backend retains the ISA flags and operation order. `arm64_abi.color_stack_words` and `x86/whole_word_spills.py` are removed. The existing observation helper's report route follows the moved command. Design.md Boundary Rules requires observable native operations to be explicitly represented in eBPF in a form the verifier can check, faithfully matching native P. The allocation, whole-word tag writes, RETURN/MAP_VALUE behavior, P, compiler flags, timing path, loader and checker are preserved.

The source audit compares all ten moved MIR function ASTs, the auxiliary allocator, the CLI and all eight existing shared-stage functions. The existing stage differs only in the moved command path, and arm64's generator differs only in imports. The remaining ABI module is unchanged. The existing observation helper changes one path. Production migration is +446/-454 lines, net -8; the existing helper is +1/-1 and freeze authorization is +1. No new tests or configuration are added.

Both rounds generated 20/20 B with zero generation errors, one attempt per request and fixed source identities. Every canonical B pair is `same` under bsame.py. Executable sections, relocations, map/data representation and BTF types retain their canonical identities. All twenty keep their retained sample verdicts, with zero new checker loads and zero timing runs. These counts are the named sample; application-wide counts remain the coordinator census measurements.

| ISA | Application | Before generated | After generated | Same B | Before accepted | After accepted |
|---|---|---:|---:|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 | 0 | 0 |
| arm64 | tetragon | 1 | 1 | 1 | 0 | 0 |
| arm64 | tracee | 2 | 2 | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 | 0 | 0 |
| x86 | otel | 1 | 1 | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 | 0 | 0 |
| x86 | tracee | 1 | 1 | 1 | 1 | 1 |

Historical summaries were read through vlog.py before migration. post-FxkVRC has B49 jump-sequence complexity after 720924 processed instructions; post-nviD7W has B4185 scalar memory access after 1039; post-4PVpCs has B5912 unbounded map-value pointer arithmetic after 1129; post-EeZd6b has B82 jump-sequence complexity after 557091. The log summaries report verdict unknown; the retained sample manifests record these four refusals. The logs and original measurements are retained without a new load. The xframe8 saved candidate and its post-039emL B3860 refusal were read as handoff context; that unlanded implementation is outside this migration.

Python syntax, whitespace, source audits, caller audit, commit hooks and all twenty B comparisons passed. Two workers used CPUs 10-11 under a 6 GiB virtual-memory limit each, with a private packet-bounds build. Raw logs, objects, generation receipts, manifests, source identities, audits, scripts and landing output: `/workspaces/kprog-raw/vlink/pass3-frame-vlink7-20261203/`.

Exact next step: inspect master and the landed xframe9/aframe21 receipts before importing any new frame component. Start from `kprog/verifier_shaping.py:color_stack_words`, `frame_allocation`, `automatic`, the pass-3 inventory above and both task receipts. Keep RETURN/MAP_VALUE cohorts and compare newly generated B with retained B before any load. Then continue the shared range/provenance, loop and call/return migrations (passes 2, 4 and 5). This completes migration of the frame components that were on this task's baseline. The full five-pass migration remains open; this completed step has no blocker.


## Shared range/provenance analysis migration

Production commit: `6682607a340c2ae91306465eae725097eb60c9e2` (+717/-684 production lines, net +33). Generated candidate: `ea08c89e12a42c0c9b892e2826c3104f7a1a6ab3`. Baseline: `73d76f8ee6b86f9ac58fb46f4e5bb009581516eb`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. `verifier_shaping.py:Arm64RangeProvenance` owns the four former arm64 range analyses and two ordered rendering blocks: entry/joined SKB headlen provenance, nonnull map-value intervals, halfword slices, high-bit slices across independent loads, W-mask operands and signed/unsigned CSEL comparisons. The generator supplies the existing decoded ISA bindings. Old analysis definitions and rendering blocks are deleted from the generator. Access-range shaping, bounded-copy rendering and comparison shaping keep their original order. The shared LLVM IR range implementation continues to serve x86 and arm64 at `x86/packet_bounds_ir.cpp`.

This follows design.md Boundary Rules: native branches, flags, map and packet accesses are represented faithfully in verifier-checkable eBPF. Four moved analysis ASTs and both rendering-fragment ASTs match the originals after undoing member/ISA bindings and replacing the rendering methods' successful returns with their original loop continues. The adapter contains no old analysis definitions. Syntax, whitespace and hooks passed. The added lines hold the ISA binding and per-function analysis state. Existing analyses and generated statements retain their bodies.

Both rounds generated 20/20 B with zero errors, one attempt per request and fixed source identities. All twenty retained-vlink7-to-baseline comparisons and all twenty baseline-to-candidate comparisons are `same` under bsame.py. The generated objects therefore keep their retained sample verdicts: x86 8/10 and arm64 8/10. New checker loads: 0. Timing runs: 0. The following are named-sample counts; application-wide counts remain the coordinator census.

| ISA | Application | Before generated | After generated | Same B | Before accepted | After accepted |
|---|---|---:|---:|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 | 0 | 0 |
| arm64 | tetragon | 1 | 1 | 1 | 0 | 0 |
| arm64 | tracee | 2 | 2 | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 | 0 | 0 |
| x86 | otel | 1 | 1 | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 | 0 | 0 |
| x86 | tracee | 1 | 1 | 1 | 1 | 1 |

Historical refusal summaries: post-nviD7W B4185 scalar access, processed 1039; post-FxkVRC B49 jump sequence complexity, processed 720924; post-4PVpCs B5912 unbounded map-value pointer arithmetic, processed 1129; post-EeZd6b B82 jump sequence complexity, processed 557091. vlog.py reports verdict unknown for these original logs; the retained manifests supply their refused labels. Their B identities remain the same. The log excerpts were not needed for this representation-preserving migration.

Generation used two workers on lab CPUs 10-11 with a 6 GiB virtual-memory limit per process and a private packet-bounds build. Raw objects, generation logs and identities, comparison output, source audit, migration/validation scripts, patch and landing log are retained at `/workspaces/kprog-raw/vlink/pass2-vlink8-20261203/`. Post-landing source bytes match the generated candidate, and wt.sh removed the task worktree. Unrelated shared-tree changes retain their state.

Exact next step: finish the remaining pass-2 runtime representation inventory in `arm64/arm64_sim_local_bpf.h` (scalar stack representatives and invalidation from e1bc8f9c2d; TRUNC32/CMP_BRANCH/CMP_BRANCH_AFTER/CMP_LSR32) and `x86/x86_sim_local_bpf.h` scalar representatives, together with the existing common LLVM range entry in `x86/packet_bounds_ir.cpp`. Start with `verifier_shaping.py:Arm64RangeProvenance`, the original pass-2 inventory above and this session's raw source audit. Move one coherent representation component with its ISA bindings, delete its old implementation, generate the same sample and compare to this session's after objects before any changed-B load. Indirect/call target provenance and bounded-copy/loop components remain with passes 5 and 4. The full five-pass goal and both whole-corpus censuses remain open. This completed analysis/rendering migration has no blocker.


## Scalar-stack and compare representation migration

Production commit: `ed9483782d0ea3b0bcef4de8c58735a6b6c95435` (production +313/-287, net +26; one freeze-register line). Baseline: `037ecbaecae0e9adbb34b85947551b01f750d261`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. `kprog/verifier_range_shaping.h` now owns both ISA scalar-stack representatives and their tag/lifetime handling, arm64 saved-scalar invalidation and alias policy, ALU32 range materialization, and CMP_BRANCH/CMP_BRANCH_AFTER/CMP_LSR32/CMP_GT representation. Both ISA headers include this stage component and their former definitions are deleted. The six migrated blocks retain their exact source bodies (287 lines). Architecture guards and the shared entry account for the added lines. Existing common LLVM ranges continue through `verifier_shaping.py:memory_access_typing` and `x86/packet_bounds_ir.cpp`.

The change follows design.md Boundary Rules: native branches, flags and observable memory operations remain faithfully represented as verifier-checkable eBPF. Source-block equality, whitespace checks, hooks and post-landing source hashes passed. Generated C uses the shared component through both ISA headers; no compatibility implementation remains.

Twenty requests generated once each with zero errors and stable source identities. Each new B compares `same` with its retained vlink8 object using bsame.py (executable sections and relocations, maps, data and BTF types). All twenty retained verdicts carry forward: x86 8/10 accepted, arm64 8/10 accepted. New checker loads: 0. Timing runs: 0. These are named-sample counts; whole-application and whole-corpus counts remain the coordinator census.

| ISA | Application | Before generated | After generated | Same B | Before accepted | After accepted |
|---|---|---:|---:|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 | 0 | 0 |
| arm64 | tetragon | 1 | 1 | 1 | 0 | 0 |
| arm64 | tracee | 2 | 2 | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 | 0 | 0 |
| x86 | otel | 1 | 1 | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 | 0 | 0 |
| x86 | tracee | 1 | 1 | 1 | 1 | 1 |

First-view historical verifier summaries were collected with vlog.py: post-nviD7W B4185 scalar memory access, processed 1039; post-FxkVRC B49 jump sequence complexity, processed 720924; post-4PVpCs B5912 unbounded map-value pointer arithmetic, processed 1129; post-EeZd6b B82 jump sequence complexity, processed 557091. Original logs expose no loader verdict to vlog.py (unknown); the retained request manifests provide their refused labels. These objects retain their refusal verdicts through the same-B comparison.

Generation used two workers on CPUs 10-11, each under a 6 GiB virtual-memory limit. Raw objects, logs, requests, migration/comparison/receipt scripts, source hashes and audit, patch and landing log are retained at `/workspaces/kprog-raw/vlink/pass2-runtime-vlink9-20261203/`. The production commit is on master, and wt.sh removed the worktree. The first commit attempt was refused because the new shared header needed a freeze-register entry; adding the task-authorized entry allowed the unchanged hook to pass.

Exact next step: migrate pass 4 loop shaping as one representation-preserving step, starting with arm64 bounded-copy recognition/rendering in `arm64/micro-prog/generate_micro_sim_proofs.py` (9feee66f5c and subsequent bounded-copy fixes), `arm64/arm64_sim_local_bpf.h:arm64_sim_bpf_copy_scalar8` and its outlining call, and `verifier_shaping.py` loop-exit fallthrough shaping. Remove the old implementations in the same change. Use this session's after-x86/after-arm64 objects as the retained 20-request sample; compare each newly generated B with bsame.py before any changed-B load. Pass 5 call/return migration and both whole-corpus censuses remain open. This completed pass-2 runtime migration has no blocker.


## Pass 4 bounded-copy and loop representation migration

Production commit: `e02442e7caf65ccb00d6f3460f1277db13552363` (production +287/-259, net +28; one freeze-register line). Baseline: `88267a6619ac740d0b96e274ef04c60bf1677328`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. The shared `verifier_shaping.py` owns arm64 native bounded-byte-copy recognition/rendering and x86 fixed copy/fill count facts. `formal/c/VerifierLoopShaping.h` owns the existing arm64 outlined byte-copy routine and its default/overridden fault-hook selection, and x86 REP STOS/MOVS and memcpy/memset representation. Both ISA headers include this component at their original definition locations. The previous definitions are deleted. MIR loop-exit fallthrough layout was already shared and remains there. The runtime header uses the existing `kprog/formal/c/*.h` source-manifest entry, with `trusted_service.py` unchanged.

This follows design.md Boundary Rules: native bounds, branch exits, flags, tagged memory operations and read-fault outcomes retain their faithful verifier-checkable eBPF representation. The Python-body AST audit removes only ISA binding and the successful renderer return. Inlining the relocated runtime definitions reconstructs both original ISA headers byte for byte. Syntax, whitespace, hook checks and post-landing source hashes passed. The diff adds the single common runtime component and the existing freeze-register entry.

The Python migration generated twenty sample requests once each; all twenty B compared same with the retained vlink9 objects. After runtime relocation, twenty final requests generated once each with zero errors and stable source identities. All twenty final B also compare same with the retained vlink9 objects using bsame.py (executable sections and relocations, maps, data and BTF types). The retained verdicts carry forward: x86 8/10 accepted and arm64 8/10 accepted. New checker loads: 0. Timing runs: 0. Counts below describe the named sample; whole-application and whole-corpus counts remain the coordinator census.

| ISA | Application | Before generated | After generated | Same B | Before accepted | After accepted |
|---|---|---:|---:|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 | 0 | 0 |
| arm64 | tetragon | 1 | 1 | 1 | 0 | 0 |
| arm64 | tracee | 2 | 2 | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 | 0 | 0 |
| x86 | otel | 1 | 1 | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 | 0 | 0 |
| x86 | tracee | 1 | 1 | 1 | 1 | 1 |

Historical logs were summarized first with vlog.py: post-FxkVRC B49 jump complexity, processed 720924; post-EeZd6b B82 jump complexity, processed 557091. The parser reports unknown loader verdict for these historical stderr files; their retained manifest labels are refused. No historical B was loaded again.

Generation used two workers on CPUs 10-11, each under 6 GiB virtual memory. Raw objects, per-request generation receipts, source audits, patches and logs are retained at `/workspaces/kprog-raw/vlink/pass4-vlink10-20261203/`. An initial runtime-migration script stopped on its fallback-string assertion before editing production source. Its subsequently launched unchanged-source generation was stopped by its own process group; its partial `final-*` output and `generation-final.log` remain retained. Corrected runtime migration generated the complete final sample under `runtime-*`. Every generation remains under its own directory. The landed source and worktree removal were verified.

Exact next step: pass 5 calls and returns. Start from `arm64/micro-prog/generate_micro_sim_proofs.py:return_targets`, `append_indirect` and `append_insn`, x86 `indirect_targets`, `append_indirect` and `append_branch_or_ret`, both ISA headers' whole-word RETURN-tag/callee-frame handling (e844148e79), and function metadata consistency e2acbd78ac. Move the existing representations into the shared stage, delete their old implementations, generate against this session's retained `runtime-x86`/`runtime-arm64` objects and compare before any changed-B load. Pass 5 and both whole-corpus censuses remain open. This completed pass-4 migration has no blocker.


## Shared call and return migration; five-pass summary

Production commit: `52be35a0105c07a928e62e85adc6c55461049dc6`. Candidate: `ae0b16cf6470ec010ef635f58486912b693b0311`. Baseline: `e84a846521f37a477ecdd6f0b2dad7fd20c0f2d0`. Verification-tool commit: `c6db3ef927932077af2c9cbe7b9507c483d222f9`. `verifier_shaping.py:X86CallReturnShaping` owns the existing finite indirect-target CFG analysis and branch/call/return rendering. `Arm64CallReturnShaping` owns finite indirect targets, per-return continuations and instruction/call/return rendering. The generators and range renderer call these owners; their former definitions are deleted. `formal/c/VerifierCallShaping.h` holds the original arm64 packed whole-word tags and both ISA native return/call representations, with their previous definitions deleted. The existing recovery-form check follows the moved renderer. Design.md Boundary Rules requires native helper calls, exit/return values, relocations and callee/caller registers to be explicitly represented faithfully in verifier-checkable eBPF.

Seven moved Python method bodies match their originals after reversing ISA/method binding and normalizing docstring indentation. Complete adapter ASTs match after reversing only call routing and removing the new import/instance. Existing shared-stage AST matches after reversing two range-renderer calls. Both original runtime headers reconstruct exactly from their moved source blocks. The existing recovery check passes 156 forms and retains its 24 named exclusions. The first arm64 generation attempt recorded ten Python initialization errors before B emission; moving instance initialization after its import fixed that ordering. These errors and logs remain in the raw directory. Final generation produced 20/20 B, each on attempt 1 with stable recorded source identities. Final twenty bsame comparisons all report `same`. x86 generation used the same x86 code; the subsequent changes update only the arm64 initialization/range-renderer reference and whitespace. Post-landing source hashes match the final source audit.

Named-sample counts (whole-application counts remain the coordinator census):

| ISA | Application | Generated before | Generated after | Same B | Accepted before | Accepted after |
|---|---|---:|---:|---:|---:|---:|
| arm64 | bcc | 3 | 3 | 3 | 3 | 3 |
| arm64 | cilium | 2 | 2 | 2 | 2 | 2 |
| arm64 | katran | 1 | 1 | 1 | 1 | 1 |
| arm64 | otel | 1 | 1 | 1 | 0 | 0 |
| arm64 | tetragon | 1 | 1 | 1 | 0 | 0 |
| arm64 | tracee | 2 | 2 | 2 | 2 | 2 |
| x86 | bcc | 1 | 1 | 1 | 1 | 1 |
| x86 | cilium | 5 | 5 | 5 | 5 | 5 |
| x86 | katran | 1 | 1 | 1 | 0 | 0 |
| x86 | otel | 1 | 1 | 1 | 1 | 1 |
| x86 | tetragon | 1 | 1 | 1 | 0 | 0 |
| x86 | tracee | 1 | 1 | 1 | 1 | 1 |

Retained acceptance totals: x86 8/10 and arm64 8/10. New checker loads: 0. Timing runs: 0. Historical log summaries were read first with vlog.py: post-FxkVRC B49 jump-sequence complexity, 720924 processed; post-EeZd6b B82 jump-sequence complexity, 557091 processed. The original logs report verdict unknown through vlog.py; sample manifests retain their refused labels. Their canonical B is unchanged.

The shared stage now has all five pass owners:

| Pass | Existing representations now owned by the stage | Former copies removed |
|---|---|---|
| 1 memory access typing | `memory_map_bindings`, `memory_map_declarations`, `readonly_load_declarations`, `fault_recovered_load`, `memory_access_typing`; `formal/c/VerifierMemoryShaping.h` native recovered-read runtime | ISA backend orchestration, map/readonly rendering, x86 recovery selection and runtime copies |
| 2 ranges and provenance | `Arm64RangeProvenance`; `verifier_range_shaping.h` scalar-stack/tag, ALU32 and comparison representations; shared LLVM bounds implementation through `memory_access_typing` | Arm64 range analyses and rendering blocks; both ISA scalar-stack and arm64 comparison macro copies |
| 3 frame allocation | `color_stack_words`, `frame_allocation`, MIR spill packing, dead-address/storage layout | `arm64_abi.color_stack_words`, `x86/whole_word_spills.py`, former adapter backend orchestration |
| 4 bounded loops and copies | `append_bounded_copy`, `annotated_fixed_count_ops`, MIR loop-exit ordering; `formal/c/VerifierLoopShaping.h` byte copies, REP and libc representations | Arm64 bounded-copy rendering; x86 count analysis; both ISA copy runtime copies |
| 5 calls and returns | `X86CallReturnShaping`, `Arm64CallReturnShaping`; `formal/c/VerifierCallShaping.h` call/return and packed tag words | Seven generator functions and both ISA call/return runtime blocks |

The arm64 static outlined-copy linkage from e2acbd78ac already moved with pass 4, preserving consistent func_info emission. e844148e79 whole-word tag writes remain in the moved packed-tag runtime and shared scalar-invalidation representation. LLVM bounds transformations remain in the common `x86/packet_bounds_ir.cpp` implementation reached by both architectures. ISA decoding and faithful instruction semantics retain their ISA adapters. The stage changes B's representation; native P, the timing path, trusted service, loader and stock checker retain their code.

Pass-5 production line count: +781/-758, net +23; existing test call +1/-1; freeze authorization +2. Cumulative named migration/integration commits: +2858/-2622, net +236 production lines, with exact commits and exclusions in calls-vlink11-migration-line-counts.json. Receipts, documentation, test paths and freeze rows are excluded from that production total. No test suite or mode is added.

Hooks, whitespace, source audits, twenty canonical B comparisons, recovery forms, landing, push and final source hashes passed. The task worktree was removed by wt.sh. Raw output, original errors, scripts, objects and logs: `/workspaces/kprog-raw/vlink/pass5-vlink11-20261203/`. Two generation workers used CPUs 10-11 with a 6 GiB virtual-memory limit each and a private copy of the existing packet-bounds executable.

Exact next step: the five-pass representation migration is landed. The coordinator continues both per-program censuses on master, records application counts and attributes any changed verdict to its landing commit. Start from `kprog/results/verify-baseline-20261202/{requests.tsv,verdicts.tsv}`, this section's calls-vlink11-comparison.json and retained objects named there. Compare regenerated B with retained B before any new load. The twenty-program sample preserves 16 accepted and 4 refused verdicts; it establishes no whole-corpus gain. Whole-corpus acceptance closure remains open. This completed migration has no blocker.
