# arm64 Tracee range translation findings

Run: atrrange, continued 2026-12-03. Source base: da15e797e861f086984514c587125f904ca66017.
Per-program load utility source: 90eb95b995f2dd20e4f33995d7b83b62bc32ca9f.

The candidate lowers adjacent unsigned CMP/branch pairs to direct comparisons, keeps the same NZCV values, and expresses complete high-slice comparisons as equivalent bounds on the original 32-bit value. The edited source files and hashes are retained in candidate.patch and source.sha256.

The change follows the design sentence in kprog/docs/design.md: use a faithful target-ISA interpreter, a pure translator that inserts no checks. The candidate changes B generation. P and the stock checker retain their recorded sources.

## Counts

The full Tracee baseline has 62 accepted, 92 refused and 15 requests without P. The application has 154 requests with P.
The 72 newly generated and individually loaded requests have before counts {'refused': 25, 'accepted': 47} and after counts {'accepted': 50, 'refused': 22}. The checked subset lost 0 previous acceptances. Full-application after counts remain incomplete.
The 21 named requests start at 0 accepted / 21 refused. Their candidate outcomes are {'refused': 14, 'accepted': 3, 'generation-error': 4}.

| Request | Before | Candidate |
|---|---|---|
| post-3mXO9a | refused | refused |
| post-B0KoCB | refused | refused |
| post-B8AtyB | refused | refused |
| post-BaOvv0 | refused | refused |
| post-FALQqL | refused | refused |
| post-HjFXMH | refused | refused |
| post-LZV15h | refused | refused |
| post-MK9IhI | refused | refused |
| post-NKrkzP | refused | refused |
| post-OS7OZf | refused | accepted |
| post-RWetOk | refused | refused |
| post-TnsNgx | refused | generation-error |
| post-X3m69G | refused | generation-error |
| post-bdmdyi | refused | generation-error |
| post-djjiwy | refused | refused |
| post-jJuo6l | refused | accepted |
| post-nlZ2UW | refused | generation-error |
| post-r9Lp3W | refused | refused |
| post-tOqwks | refused | refused |
| post-xQk7Ho | refused | accepted |
| post-zxoS6w | refused | refused |

## Instruction evidence

P-instructions.json records the native instruction addresses and comparison windows for each request. comparison-evidence.json records the baseline B register state and failing instruction, candidate load tail where one exists, and generation identity for each request. verdicts.tsv names each outcome and its retained raw log.

The accepted named requests are post-OS7OZf, post-jJuo6l, post-xQk7Ho.

For post-RWetOk, P at 0xaba18 extracts bits 8 through 15 with ubfx w9,w8,#8,#8, compares the result with 124 at 0xaba1c, and on the successful path forms the address using w8,uxth at 0xaba24. B instruction 4895 masks the comparison temporary with 65280 and instruction 4896 compares it with 31999. The address operand at instruction 4897 is independently masked with 65535 and keeps that upper bound. The candidate complete-slice matcher excludes this truncated slice, so this request remains a B-side range-information task.

For post-NKrkzP, the candidate reaches B instruction 53275, a one-byte read at offset 256 of the 256-byte simulator stack map. This is a separate remaining translation question; the recorded instructions do not establish a P-side defect.

Other completed named requests retain the exact stock-checker refusals in verdicts.tsv, including processed-instruction limits, jump-complexity limits and pointer arithmetic types. Their range progress does not constitute acceptance.

## Delivery and next work

The candidate was saved and the detached task worktree dropped. The mandated commit helper unconditionally enters the shared tree and updates master; it cannot create the detached worktree commit required by the task workflow. Production therefore remains unlanded. The shared-tree commit contains this receipt and saved evidence.

Generation failures include LLVM ERROR: out of memory under the inherited 4294967296-byte address-space cap. A full-application check needs a generation arrangement within the task memory allowance before a production change can land.

Next: provide worktree-aware support in the mandated commit helper, restore the saved candidate in a fresh task worktree, address the truncated-slice offset in post-RWetOk, and continue newly generated per-program checks for the remaining refusals and the full application.

Raw logs and manifests: /workspaces/kprog-raw/atrrange/. Each retained run keeps its own result. The baseline snapshot is baseline-verdicts.tsv; local branch/NZCV checks recorded 694566 observations and rendering checks recorded 11 cases. Timing remained frozen.

## atrrange7: continued candidate load

Run: atrrange7, 2026-12-03. The existing atrrange6/gen-v5 generation was completed before this load. Source base: 694de620c9bb314224566dbc63c79e61fa249477; observed candidate source hashes and saved patch are in atrrange7-source.json and atrrange7-candidate.patch. The per-program load utility source is 7af777daa2130dff6b77289e410a0e3e1cdbb473.

One newly generated B was loaded once on spark-d5fe in a two-vCPU, 2 GiB KVM guest. Its object SHA-256 is 2a269baa9c7a565c0509058375c1c82b22e5fd4f99c416de0ffbd27b21994b5d. The earlier gen-v4 object has SHA-256 9b82d4b5ae222afac30404c1fcc6ac249587556d2f56506eea38dbd5107ff9a6.

| Application / scope | Before | This step |
|---|---|---|
| Tracee historical application baseline | 62 accepted / 154 with P; 92 refused; 15 no P | Full application after count unmeasured |
| Tracee historical named group | 0 accepted / 21 | Full group after count unmeasured |
| Tracee post-RWetOk | refused | refused |
| Tracee post-r9Lp3W | refused | generation error; no load |

post-RWetOk: first stock-checker refusal `R1 max value is outside of the allowed memory range`, B instruction 65012, 1044313 processed instructions. The preceding gen-v4 result was a refusal at B instruction 65010 with 1040218 processed instructions; each run retains its own record. The loaded subset remains 0 accepted / 1, with zero accepted-to-refused transitions in that subset. The new candidate does not complete this range problem.

post-r9Lp3W: generation stopped with `fatal error: 'bpf_helpers.h' file not found`. Its generation log is retained under /workspaces/kprog-raw/atrrange/atrrange6/gen-v5/arm64_qemu_corpus_19700101_000002_713901-post-r9Lp3W/.

The task worktree was dropped without production changes. Prior task worktrees and their existing background jobs remain with their owners. The receipt contains source identity, candidate patch and instruction evidence. Raw load records, compressed logs and transfer manifests are under /workspaces/kprog-raw/atrrange/atrrange7/.

Next: start from the saved atrrange7-candidate.patch and atrrange7-instruction-evidence.json; map the gen-v5 refusal at B65012 back to its P memory operation and determine which P bound its B address expression loses. Resolve the recorded header include failure before generating post-r9Lp3W again. Generation for any revised candidate belongs in its new task worktree; retained B are not loaded for reconfirmation. Application counts come from the coordinator census.

## atrrange8: joined truncated-slice guard diagnosis

Run: atrrange8, 2026-12-03. Worktree source base: d815781d6c. This step inspected retained atrrange6/gen-v5 artifacts and the atrrange7 load. It generated and loaded zero new B objects. Production changes: 0 lines. The retained load used kprog/verify source 7af777daa2130dff6b77289e410a0e3e1cdbb473.

post-RWetOk retains its recorded refusal: `R1 max value is outside of the allowed memory range`, B65012, 1044313 processed instructions. The checker reports a possible map offset of 65672 for a one-byte store into a 32536-byte map value.

The B object's embedded source records map B65012 to generated C line 3016, proof P address 0xe2c, and original P address 0xaba2c. Reconstruction of the recorded renderer plus saved candidate matches its recorded source SHA-256 and all 38 nearby embedded source records. All 14 native instruction kinds in the selected proof window match the original native body at the function-relative addresses. The object hashes and exact instruction evidence are in atrrange8-diagnosis.json.

P's guard at 0xaba18 extracts bits 8 through 15 of w8; the comparison at 0xaba1c and branch at 0xaba20 permit the store path when that slice is at most 124. The address at 0xaba24 uses the low 16 bits of w8. Thus its variable offset is at most 31999, and the byte store's displacement of 137 gives a maximum map offset of 32136, below 32536. B's address still allows a low-16-bit value of 65535, giving the checker-reported 65672. This is a B-side range-information loss at this store.

The saved atrrange7 candidate deliberately requires the preceding LDRH to establish zero extension before rewriting the source register for a truncated slice. Four control-flow edges enter directly at the extraction (proof addresses 0xd68, 0xd9c, 0xdc8 and 0xf28 target 0xe18). Consequently `shift.addr not in incoming` fails and this guard uses ARM64_SIM_A64_CMP_BRANCH instead of ARM64_SIM_A64_CMP_LSR32. Extending the saved source-register rewrite across that join requires a separate proof about the high source bits. The existing low-16-bit predicate itself has the equivalent bound regardless of those high bits.

| Application / scope | Before | This step |
|---|---|---|
| Tracee historical application baseline | 62 accepted / 154 with P; 92 refused; 15 no P | Full application after count unmeasured |
| Tracee historical named range group | 0 accepted / 21 | Full group after count unmeasured |
| Tracee post-RWetOk, retained atrrange7 load | refused | retained refusal; 0 new loads |

Next: start from atrrange8-diagnosis.json, atrrange8-map-retained.py and atrrange7-candidate.patch. In a fresh task worktree, represent the existing joined UBFX/CMP/branch predicate as the equivalent comparison on `source & 65535`, carrying that same masked scalar to the UXTH address while preserving the full source register and NZCV. Generate fresh post-RWetOk B with that worktree's kprog/verify/gen.py and load it once. The relevant production files are kprog/arm64/micro-prog/generate_micro_sim_proofs.py and kprog/arm64/arm64_sim_local_bpf.h. The separate post-r9Lp3W header failure remains recorded; its next generation needs the shared libbpf include path or the vendor/libbpf sparse paths. Application counts remain the coordinator census's responsibility.

The atrrange8 worktree was dropped with no production changes. Raw mapping records and reconstruction script are retained under /workspaces/kprog-raw/atrrange/atrrange8/. The current short step ends at this recorded diagnosis.

## atrrange9: joined halfword candidate generation

Run: atrrange9, 2026-12-03. Source base: 1c5983dad6665776bba7771d138e5e71aa992854. Per-program verification utility source: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes landed: 0 lines.

The saved candidate translates the existing UBFX/CMP/B.HI predicate into its equivalent comparison on the low 16 bits, carrying that scalar directly to the following UXTH ADD. Incoming edges at UBFX remain supported; incoming edges at CMP, B.HI or ADD keep the ordinary lowering. The full source register is read without rewriting it. CMP sets the same NZCV, and ADD keeps the existing scalar/pointer tag semantics. This follows the design sentence describing a faithful target-ISA interpreter, a pure translator that inserts no checks.

Validation recorded 196608 predicate/address cases and seven renderer cases. Fresh generation reached LLVM's BPF backend, which stopped with `fatal error: error in backend: Branch target out of insn range`. There is no generated B object and no stock-verifier load for this candidate. The raw generation log retains the exact compiler command. Three earlier preparation attempts recorded missing sparse dependencies or the linked vendor-header source-identity path; the final attempt used the existing vendor tree through a worktree bind mount.

| Application / scope | Before | This step |
|---|---|---|
| Tracee historical application baseline | 62 accepted / 154 with P; 92 refused; 15 no P | Application after count unmeasured |
| Tracee named range group | 0 accepted / 21 | Group after count unmeasured |
| Tracee post-RWetOk | refused | generation error; 0 new loads |

The retained atrrange7 verdict for post-RWetOk remains refused at B65012 with 1044313 processed instructions. This step does not produce a new verifier verdict. post-r9Lp3W was not regenerated.

The task worktree was dropped. The receipt retains atrrange9-candidate.patch, atrrange9-generation.json and atrrange9-check.json. Raw preparation, generation records and validation are under /workspaces/kprog-raw/atrrange/atrrange9/. Timing remained frozen.

Next: start from atrrange9-candidate.patch and atrrange9-generation.json. In a fresh worktree, inspect the recorded failing backend command and represent the candidate's control flow so LLVM can emit its branches while preserving the same UBFX/CMP/B.HI/UXTH semantics. The edited source is kprog/arm64/micro-prog/generate_micro_sim_proofs.py; existing conditional-branch lowering is in kprog/arm64/arm64_sim_local_bpf.h. Before generation, populate the worktree's kinsn/module/include, kprog/libnativeloader and kprog/formal sparse paths; use a bind mount for vendor/libbpf so resolved source identities stay inside the worktree. Generate a newly revised post-RWetOk B with that worktree's kprog/verify/gen.py and load it once. Application totals come from the coordinator census.


## atrrange10: long-jump candidate and remaining branch locations

Run: atrrange10, 2026-12-03. Source base: 9c0caeb27d05b605e61d645782df3ddfeca3622b. Per-program verification utility source: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes landed: 0 lines.

The saved candidate extends atrrange9 with a BPF gotol for each matched halfword-guard refusal edge; native compilation retains the same C goto. The original UBFX/CMP/B.HI/UXTH predicate, source-register contents, NZCV and address calculation remain unchanged. Validation passed 196608 predicate/address cases and seven renderer cases. This follows the design sentence describing a faithful target-ISA interpreter, a pure translator that inserts no checks.

Fresh generation stopped with LLVM's Branch target out of insn range after 111.1 seconds. An assembly-only diagnostic followed by object generation recorded the same backend refusal after 108.3 seconds. Both attempts produced zero B objects; there were zero stock-verifier loads.

The diagnostic assembly contains 38 gotol edges. The assembly parser located three remaining short edges at slots 54693, 54985 and 55277, all targeting slot 8891, with displacements -45803, -46095 and -46387. Debug locations identify generated C lines 5822, 5835 and 5848: ARM64_SIM_A64_JCC for native P labels 0x1bcc, 0x1bdc and 0x1bec. Their common target corresponds to P 0x18c, generated C line 420. Reconstructed generated C has MD5 9fb45b90b871a810b8ff832c622eb0b4, matching the compiler's assembly file identity. These locations describe compilation, not a checker verdict.

| Application / scope | Before | This step |
|---|---|---|
| Tracee historical application baseline | 62 accepted / 154 with P; 92 refused; 15 no P | Application after count unmeasured |
| Tracee named range group | 0 accepted / 21 | Group after count unmeasured |
| Tracee post-RWetOk | refused | generation error; 0 new loads |

The retained atrrange7 refusal remains B65012, 1044313 processed instructions. The worktree was dropped. The candidate, generation and branch diagnostics, validation and mapping scripts are retained in this receipt. Raw logs stay at /workspaces/kprog-raw/atrrange/atrrange10/. Assembly and reconstructed C intermediates were removed after mapping. Timing remained frozen.

Next: Start from atrrange10-candidate.patch and atrrange10-branches.json in a fresh worktree. Give the existing ARM64_SIM_A64_JCC edges at P 0x1bcc, 0x1bdc and 0x1bec a long-distance encoding while preserving their predicates and NZCV; they all target the block corresponding to P 0x18c. The implementation starts in kprog/arm64/arm64_sim_local_bpf.h and kprog/arm64/micro-prog/generate_micro_sim_proofs.py. Generate fresh post-RWetOk B with that worktree kprog/verify/gen.py and load it once if generation succeeds. Populate kinsn/module/include, kprog/libnativeloader and kprog/formal sparse paths first. Application totals remain the coordinator census responsibility.


## atrrange11: generated long conditional edges and first load

Run: atrrange11, 2026-12-03 UTC. Source base: 8d0c74a4433d1d2a57719a73529568315b580c69. Per-program verification utility source: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes landed: 0 lines.

The saved candidate extends atrrange10 by encoding ARM64_SIM_A64_JCC with an inverted short branch over gotol. Both native forward and backward JCC edges retain their predicate, fallthrough and NZCV. The existing joined-halfword translation remains in the candidate. The design sentence followed is the faithful target-ISA interpreter, a pure translator that inserts no checks. The candidate contains 54 added and 4 removed production lines; its incremental header change contains 4 added and 4 removed lines.

Validation passed 196608 predicate/address cases and seven renderer cases. Fresh post-RWetOk generation succeeded in 96.1 seconds. The resulting B object is 3292112 bytes and contains 100 gotol instructions. Disassembly records the short condition skipping exactly one long-jump instruction. The ELF defines arm64_sim_bpf_copy_scalar8 and trusted_arm64_arm64_sim_xdp.

One stock-verifier load ran on spark-9773 in the task's KVM guest. The checker refused before instruction analysis: `number of funcs in func_info doesn't match number of subprogs`; processed instructions 0, stack depth 0, B index unavailable. The load returned rc 2. The source-object, input and tool hashes are in atrrange11-manifest.json. Each retained verdict keeps its own run.

| Application / scope | Before | This step |
|---|---|---|
| Tracee historical application baseline | 62 accepted / 154 with P; 92 refused; 15 no P | Application after count unmeasured |
| Tracee named range group | 0 accepted / 21 | Group after count unmeasured |
| Tracee post-RWetOk | atrrange7 refused at B65012, processed 1044313 | atrrange11 refused before instruction analysis, processed 0 |

No acceptance gain was measured. The task worktree was dropped and the candidate saved. Raw generated B, inputs, generation records and guest logs remain under /workspaces/kprog-raw/atrrange/atrrange11/. Application totals remain the coordinator census responsibility. Timing remained frozen.

Next: Start from atrrange11-candidate.patch, atrrange11-load.json, atrrange11-manifest.json and the retained generated B under /workspaces/kprog-raw/atrrange/atrrange11/gen/. Diagnose the func_info/subprogram-count mismatch from the ELF .BTF.ext, relocations and the instruction/func_info arrays submitted by kprog/verify/verify_b.cpp and its loader dependencies. Compare against the retained atrrange7 object without loading it again. The changed translation sources are kprog/arm64/arm64_sim_local_bpf.h and kprog/arm64/micro-prog/generate_micro_sim_proofs.py. Preserve stock-checker requirements and all P semantics; generate a revised post-RWetOk B and load once after a concrete correction. Populate kinsn/module/include, kprog/libnativeloader and kprog/formal sparse paths before generation. Use the Windows OpenSSH client for spark1.


## atrrange12: range-only candidate and backend emission failure

Run: atrrange12, 2026-12-03 UTC. Source base: 81250bc5e8d3529f4d34df23c0725d1dc8bbd7fd. Verification utility source: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes landed: 0 lines.

The saved candidate applies only the joined-halfword range translation from atrrange11: 50 added production lines, 0 removed. The common long-branch encoding and byte-copy static linkage are supplied by master. It carries the equivalent existing UBFX/CMP/B.HI predicate onto the UXTH address operand while preserving the source register, CMP flags and existing address/tag semantics. This follows the design sentence describing the faithful target-ISA interpreter, a pure translator that inserts no checks. Seven renderer cases and 196608 predicate/address cases passed.

Fresh generation of post-RWetOk stopped after 148.2 seconds. The native proof, frontend bitcode, bounds normalization and pre-prologepilog MIR commands returned 0. Object emission from trusted_arm64.bpf.ordered.mir returned -11 (SIGSEGV); the retained backtrace reaches llvm::MCAssembler::layout and AsmPrinter::doFinalization. The active backend route is kprog/arm64/trusted_specializer.py:48-75, last changed by 79355074fb32b72ca425df2d9aab6fe68a6baef1. The crash cause remains unresolved. There were zero generated B objects and zero new stock-verifier loads.

| Application / scope | Before | This step |
|---|---|---|
| Tracee historical application baseline | 62 accepted / 154 with P; 92 refused; 15 no P | Application after count unmeasured |
| Tracee named range group | 0 accepted / 21 | Group after count unmeasured |
| Tracee post-RWetOk | atrrange11 refused before instruction analysis; processed 0; B index unavailable | Generation error; 0 new loads; no verifier verdict |

The candidate, validation, generation record, backend commands/backtrace and result are retained in this receipt. Raw output stays under /workspaces/kprog-raw/atrrange/atrrange12/. Worktree state is saved under /workspaces/kprog-raw/worktrees-saved/kprog-atrrange12-20261203T043728Z and the task worktree was dropped. Timing stayed frozen. Application totals remain the coordinator census responsibility.

Next: In a fresh task worktree apply atrrange12-candidate.patch, then diagnose the ordered-MIR object-emission SIGSEGV before scheduling a load. Start with atrrange12-backend-diagnostic.json and the raw gen/*/cache.json commands. The active backend route is kprog/arm64/trusted_specializer.py:48-75 (last changed by 79355074fb32b72ca425df2d9aab6fe68a6baef1); its block-layout helper is prefer_loop_exit_fallthrough in kprog/x86/whole_word_spills.py. Inspect how the generated inline-assembly long edges and block labels pass through that route. The SIGSEGV cause is unresolved. Keep the range candidate in kprog/arm64/micro-prog/generate_micro_sim_proofs.py and all native P semantics. After a concrete backend correction generate a fresh post-RWetOk B and load it once. The full 21-program group and application totals then come from their named loads and coordinator census.


## atrrange13: fresh generation and stack refusal

Source base: e32478ccfc636407a288294ed0fb049185f32852. Per-program verification utility source: 7af777daa2130dff6b77289e410a0e3e1cdbb473. Production changes landed: 0 lines. The 50-line candidate remains saved for the next step and follows the design sentence describing a faithful target-ISA interpreter, a pure translator that inserts no checks.

Seven renderer cases and 196608 predicate/address cases passed. Fresh post-RWetOk generation succeeded in 156.5 seconds with the existing basic-block label preservation. One new stock-verifier load on spark1 refused at B88833: `invalid write to stack R10 off=-648 size=8`. It processed 448513 instructions and reported stack depth 504. ELF disassembly contains the same `*(u64 *)(r10 -648) = r2` following `r2 = 0`; its debug location is generated C line 4020, block LBB_END0_19063. The diagnostic records the preceding register states and branches. This step does not classify the store as P-side and does not establish acceptance of the original range predicate.

| Application / scope | Before | This step |
|---|---|---|
| Tracee historical application baseline | 62 accepted / 154 with P; 92 refused; 15 no P | Application after count unmeasured |
| Tracee named range group | 0 accepted / 21 | 0 accepted / 1 newly loaded; 20 unmeasured |
| Tracee post-RWetOk | Refused; preceding atrrange11 load stopped at function metadata, processed 0 | Refused at B88833; 448513 processed |

The guest exited after its one load. The candidate worktree was dropped, saved under /workspaces/kprog-raw/worktrees-saved/kprog-atrrange13-20261203T053534Z. Raw generation and load outputs stay at /workspaces/kprog-raw/atrrange/atrrange13/. The receipt includes the generated-object hashes, verifier log, guest log, 21-request list and diagnostic. Timing stayed frozen; other applications were not generated or loaded.

Next: start from atrrange13-result.md and atrrange13-load-diagnostic.json. Apply atrrange13-candidate.patch in a fresh task worktree. Reconstruct generated C line 4020 and retain pre-prologepilog/ordered MIR to trace B88833's -648 slot through kprog/arm64/trusted_specializer.py:compile_simulator_backend and kprog/x86/whole_word_spills.py. Determine whether the slot is a compiler spill or simulated-stack access. After a concrete B correction, generate a fresh post-RWetOk and load once. Then generate/load the other 20 requests from atrrange13-range-group.tsv, landing only with gains and no losses among the named programs. Application totals come from the coordinator census.
