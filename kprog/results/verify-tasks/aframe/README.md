# arm64 auxiliary-frame task

## aframe6: auxiliary-cell lifetime draft and generation blocker

Source commit: `34732ff8e8607bc77fe9f262a40c575eaab83032`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verification tree: `321c65c8652e7ca75357c242defa7d0ee033c228`.
No B reached generation or a stock-verifier load in this step.

| Application | Named programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee | 11 | 0 | 0 | 0 |

The baseline cohort is `/workspaces/kprog-raw/aframe/affected.tsv`.
The retained `post-NseALb` read-set result has frame offset 680 bytes and
first refusal at B instruction 59213: `invalid write to stack R10 off=-664 size=8`.
This step restored the read-set candidate and added the retained lifetime draft.
The draft shares auxiliary cells for disjoint native-value lifetimes, retaining
separate cells for overlapping values. Twelve read-set checks, seven lifetime
checks, and the existing 156-form read-recovery check passed.

Generation of `post-NseALb` stopped before compilation in three separate output
directories. The first two failures named sparse-checkout omissions:
`kinsn/module/include/native_lab_trusted_wire.h`, then
`kprog/libnativeloader/src/native_loader.cpp`. Adding those tracked paths reached
the next failure in `kprog/trusted_service.py:216`: source identity resolves
`vendor/libbpf/include/asm/barrier.h` through the prescribed worktree symlink,
then requires the resulting shared-tree path to be relative to the task root.
The resulting `ValueError` prevents generation. The summary retains each attempt.

The draft is saved as `/workspaces/kprog-raw/aframe/aframe6-candidate.patch`
and `/workspaces/kprog-raw/worktrees-saved/kprog-aframe6-20261203T033804Z/`.
The worktree was dropped. No production change landed.
Raw checks, scripts, inputs, and generation receipts remain under
`/workspaces/kprog-raw/aframe/aframe6-*` and `gen-aframe6-lifetime*`.

Next step: make the worktree source manifest support the prescribed shared
libbpf header link while preserving content identities. Then create a fresh
worktree, include the two tracked header directories, apply
`aframe6-candidate.patch`, run `aframe6-check.py` and
`aframe6-lifetime-check.py` with the new worktree import path, and generate
`aframe6-1.tsv` into a new output directory using that worktree's
`kprog/verify/gen.py`. Load newly generated `post-NseALb` once with the stock
arm64 verifier. Continue the 44-program cohort if it gains acceptance.

## aframe7: lifetime candidate reaches BPF backend branch-span refusal

Source commit: `ae605df1597823e07a65a2c59723a20a1a8e27a8`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verification tree: `321c65c8652e7ca75357c242defa7d0ee033c228`.

| Application | Named programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee | 11 | 0 | 0 | 0 |

The fresh worktree applied `aframe6-candidate.patch`. Twelve read-set checks
and seven lifetime checks passed. Adding tracked sparse paths
`kinsn/module/include`, `kprog/libnativeloader`, and `kprog/formal/generated`
provided the generation inputs. The prescribed read-only libbpf bind mount
allowed source-manifest generation. Default Git submodule diff traversal
failed because its mounted `.git` file points to the shared checkout's module
metadata; the saved candidate uses `git diff --ignore-submodules=all`.

The first `post-NseALb` generation attempt stopped at the missing tracked
`kprog/formal/generated/arm64_decode.h` include after 6.8 seconds. The next
attempt, with that directory present, reached BPF object generation and stopped
after 133.9 seconds with `fatal error: error in backend: Branch target out of
insn range`. The failing command compiled `trusted_arm64.bpf.bounds.bc` into
`trusted_arm64.bpf.o`. Both attempts remain under their separate raw directories.
No B object was produced and no stock-verifier load occurred. These are compiler
failures; they establish no new verifier verdict or P-side refusal.

Raw records and candidate: `/workspaces/kprog-raw/aframe/aframe7-*`,
`gen-aframe7-lifetime/`, and `gen-aframe7-lifetime-ready/`. The summary records
the candidate digest and the generation tool identities. The worktree was
dropped and no production change landed. Spark SSH access was unavailable;
the prepared lab TCG loader did not run because B generation failed.

Next step: start a fresh task worktree, include the three tracked directories
above, apply `aframe7-candidate.patch`, and inspect the auxiliary-binding
expansion in `kprog/arm64/arm64_sim_local_bpf.h` and
`kprog/arm64/micro-prog/generate_micro_sim_proofs.py`. Reduce B's branch span
while preserving the native-value read sets and lifetimes computed in
`kprog/arm64/micro-prog/arm64_abi.py`. The design sentence at
`kprog/docs/design.md:526` requires pointer semantics to map one-to-one to the
verifier's eBPF pointer operations. Generate `aframe7-1.tsv` once with the new
candidate, then load newly generated `post-NseALb` once. Continue the named
44-program cohort after a gain.

## aframe8: lifetime candidate compiles with long conditional branches

Source commit: `e9525c29a56a53fb0bdc2f2440e37934c068417e`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verification tree: `321c65c8652e7ca75357c242defa7d0ee033c228`.

| Application | Named programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee | 11 | 0 | 0 | 1 |

The saved lifetime candidate used the long conditional branch encoding from
the atrrange11 candidate header. The range-specific generator change from
that candidate was separate from this trial. Twelve read-set checks and
seven lifetime checks passed. One newly generated `post-NseALb` B object
completed in 109.0 seconds. The source diff was 170 additions and 21 deletions
across three production files; it remains a saved draft.

The retained baseline log reports `invalid write to stack R10 off=-728 size=8`
at B22614, with 17,601 processed instructions. The new B's single stock-verifier
load in the arm64 TCG guest refused with
`number of funcs in func_info doesn't match number of subprogs`,
zero processed instructions and zero reported stack depth. This result
establishes the metadata refusal before instruction analysis. The frame
outcome remains unmeasured. The other 43 named programs keep their retained
verdicts; this session performed one Tracee load and zero Tetragon loads.

The summary, exact request row and compressed load log accompany this record.
Raw output is under `/workspaces/kprog-raw/aframe/aframe8-*` and
`gen-aframe8-lifetime-longbranch/`. The candidate patch is
`/workspaces/kprog-raw/aframe/aframe8-candidate.patch`; its checksum and the
generated object checksums are in the summary. The worktree was dropped and
the saved diff is also under
`/workspaces/kprog-raw/worktrees-saved/kprog-aframe8-20261203T041019Z/`.
No production change landed. Task compiler intermediates were removed;
the generated B and proof object remain on the PVC.

Next: coordinate with the atrrange continuation on the same metadata refusal.
Start from the retained `trusted_arm64.bpf.o`, `aframe8-summary.json`,
`aframe8-candidate.patch` and the atrrange11 metadata diagnostic. Inspect the
ELF `.BTF.ext`, function symbols, pseudo-call targets and the instruction and
func_info arrays submitted by `kprog/verify/verify_b.cpp` and its loader
dependencies. Preserve the stock checker's metadata requirements. After a
concrete correction, generate revised `post-NseALb` B and load it once.
Resume the 44-program cohort after a gain. The lifetime representation follows
the pointer-semantics mapping in `kprog/docs/design.md:526`.

## aframe9: lifetime candidate reaches MIR assembly crash

Generation base: `83ee10069bb346b7784424deadbc66d2a9237359`.
Verification utility commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
The task worktree applied aframe8's lifetime candidate, retaining master's
existing function-metadata and long-branch changes. Twelve read-set checks
and seven lifetime checks passed. The candidate changes three production files
by 166 additions and 17 deletions and is retained as a draft.

| Application | Named frame programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee | 11 | 0 | 0 | 0 |

Fresh `post-NseALb` generation recorded `status=error` after 172.1 seconds.
The frontend and pre-prolog/epilog MIR compilation completed. The final
`llc-18 -start-before=prologepilog` command processing the ordered MIR exited
with SIGSEGV; the recorded backtrace includes `llvm::MCAssembler::layout`,
`MCAssembler::Finish`, `MCELFStreamer::finishImpl` and `AsmPrinter::doFinalization`.
The generation wrapper returned 0 while its request record held the error.
The prepared TCG guest booted, skipped that request, and exited without loading B.
No B object or new verifier verdict was produced. The pointer-addition controls
received no new loads. This step records a compiler failure.

The full generation log, backend crash command/backtrace, request, check counts,
source identities and candidate digest are retained alongside this receipt.
Raw records: `/workspaces/kprog-raw/aframe/aframe9-*` and
`/workspaces/kprog-raw/aframe/gen-aframe9-lifetime/`.
Candidate: `/workspaces/kprog-raw/aframe/aframe9-candidate.patch`.
The worktree was dropped and saved at
`/workspaces/kprog-raw/worktrees-saved/kprog-aframe9-20261203T043828Z/`.
No production change landed. Generation removed its compiler intermediates.

Next: apply the candidate in a fresh task worktree and inspect
`kprog/arm64/trusted_specializer.py:compile_simulator_backend` and
`kprog/x86/whole_word_spills.py:prefer_loop_exit_fallthrough`; arm64's MIR
ordering entry was introduced in `79355074fb`. Preserve before/ordered MIR
in the next compiler-debug step and diagnose assembly's SIGSEGV. After a
concrete compiler correction, generate fresh `post-NseALb` B and load it once;
then continue the 44 frame programs and specified pointer-addition controls.

## aframe10: lifetime candidate reaches a 520-byte stack refusal

Source commit: `e32478ccfc636407a288294ed0fb049185f32852`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verification tree: `321c65c8652e7ca75357c242defa7d0ee033c228`.

| Application | Named programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee | 11 | 0 | 0 | 1 |

The fresh worktree applied `aframe9-candidate.patch` to master with the
label-preserving backend correction. Twelve read-set checks and seven lifetime
checks passed. Fresh `post-NseALb` B generated in 175.3 seconds. Its single load
in a Spark KVM guest running `7.0.0-rc2+` was refused at B57619:
`invalid write to stack R10 off=-520 size=8`. The checker processed 177,163
instructions and reported stack depth 512. The retained baseline refused B22614
at offset -728 after 17,601 processed instructions. Each verdict keeps its run.

The refusing sequence is `r4 = r2`, `r4 &= 16711680`, then the 8-byte spill to
`r10 -520`; `r2` is `0x60606060000`. B57612 spills another masked tag value to
`r10 -512`. The generated object's largest direct frame offset is 528 bytes.
The current blocker is auxiliary storage and compiler spill pressure in B.
This step establishes no P-side refusal. No production change landed.

The candidate remains `/workspaces/kprog-raw/aframe/aframe10-candidate.patch`
(three production files, +166/-17). Raw generation, B, checks, guest identity,
verifier log, short refusal context and hashes remain under
`/workspaces/kprog-raw/aframe/aframe10-*`, `gen-aframe10-lifetime/`, and
`aframe10-1-verdicts/`. `aframe10-summary.json` records the source and load.
The worktree was dropped after this single generation/load step.

Next: create a fresh worktree at master and apply `aframe10-candidate.patch`.
Start with `aframe10-refusal-context.txt` and the retained B object. Inspect
`arm64_sim_local_bpf.h` tag get/set and stack pointer macros,
`generate_micro_sim_proofs.py:render_program`, and
`arm64_abi.py:color_stack_words`. Reduce tag temporary or auxiliary storage
lifetime while preserving native reads and pointer identities. Keep the next
before/ordered MIR for spill attribution. After a concrete correction, generate
fresh `post-NseALb` B and load it once. Resume the 44-program frame cohort and
inherited pointer-addition controls after acceptance.

## aframe11: four-bit stack tags and a typed-pointer spill

Source commit: `06db981e15a9d209dec792d986a2909e8418a804`.
Verification tool commit: `7af777daa2130dff6b77289e410a0e3e1cdbb473`;
verification tree: `321c65c8652e7ca75357c242defa7d0ee033c228`.

| Application | Named programs | Retained accepted before | Retained accepted after | New loads |
| --- | ---: | ---: | ---: | ---: |
| Tetragon | 33 | 0 | 0 | 0 |
| Tracee original frame group | 11 | 0 | 0 | 1 |
| Tracee additional frame requests | 2 | 0 | 0 | 0 |

The added requests are `post-RWetOk` (retained refusal B88833, offset -648,
448,513 processed) and `post-3Uazo3` (B63818, offset -624, 14,133 processed).
These retained verdicts expand the named set to 46; application-wide counts
remain the coordinator census's responsibility.

The candidate applies the predecessor's auxiliary read sets and lifetime
coloring, then packs the twelve tag values into four-bit fields.
Twelve read-set checks, seven lifetime checks, and 13,068 tag-neighbor
comparisons across 33 slots passed. Fresh `post-NseALb` B generated in
163.6 seconds. One stock-verifier load in the Spark KVM guest running
`7.0.0-rc2+` refused B111: `invalid write to stack R10 off=-520 size=8`;
104 instructions processed, reported stack depth 352.

B107 reloads an `event_data_map` value pointer, B108 copies it to r1,
B109 adds 136, and B111 spills r1. Ordered MIR identifies compiler spill
slot `%stack.208`. MIR contains 32 default objects (31 eight-byte objects
and one 24-byte tag object) plus 36 eight-byte spill slots, totaling 560
bytes. The object's largest direct frame reference is 560 bytes.
The prior byte-tag trial retains its own 528-byte frame and B57619 verdict.
The blocker is generated auxiliary storage and compiler spills; P-side
attribution remains open.

The trial patch is `/workspaces/kprog-raw/aframe/aframe11-candidate.patch`
(three production files, +169/-20); no production change landed.
The worktree was dropped and saved at
`/workspaces/kprog-raw/worktrees-saved/kprog-aframe11-20261203T055110Z/`.
Raw generation, B, single-load logs, guest identity, checks and hashes remain
under `/workspaces/kprog-raw/aframe/aframe11-*`, `gen-aframe11-nibble/`,
and `aframe11-1-verdicts/`. Before/ordered MIR remains in
`/var/tmp/kprog-tmp/aframe11-mir/`; short stack/spill evidence is committed.

Next: Create a fresh task worktree at current master and apply aframe10-candidate.patch, the 528-byte byte-tag candidate. Start from aframe10-refusal-context.txt (masked tag temporaries), aframe11-mir-spill-context.txt and aframe11-mir-stack.txt. Reduce auxiliary tag invalidation/temporary lifetime in arm64_sim_local_bpf.h:ARM64_SIM_L_SCALAR_STACK_INVALIDATE and tag get/set, preserving native reads and pointer provenance; four-bit packing alone produced a 560-byte frame. Preserve before/ordered MIR and attribute the next spill. Generate fresh post-NseALb after a concrete correction and load once. After acceptance, continue the 33 Tetragon/11 original Tracee frame requests plus post-RWetOk and post-3Uazo3 (46 named requests total), and inherited pointer-addition controls. No whole-application counts are measured here.
