# aframe12: arm64 auxiliary-frame reduction

Production commit: db3677492bfb9d607ac3b2bd7da5a6b554b72cdc, landed and pushed.
Production diff: three files, +175/-21. Tests/results are separate from production.
Design sentence: kprog/docs/design.md, "simulator 在编译期针对这份数据做特化。"

The generator retains auxiliary representatives for native reads, shares cells
whose native values have disjoint lifetimes, and invalidates saved-scalar tags
by packed word. The packed operation clears exactly byte value 11 to scalar 0.
Other tags, typed representatives, and architectural stack bytes retain their
values. The checker and native P use their existing code.

## Per-program result

Run: arm64_qemu_corpus_19700101_000002_713901, request post-NseALb.
Generation source: 36814bb768ecde6ea6aa2e63eb3e4a1ded8027de plus
/workspaces/kprog-raw/aframe/aframe12-candidate.patch, committed as 20a442f98b
and rebased to db3677492b. The three production files match across that rebase.
Verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
The guest script matches that tree's kprog/verify/verify_guest.py byte for byte.

| Trial | Verdict | B refusal | Processed | Maximum direct frame reference |
| --- | --- | --- | ---: | ---: |
| aframe10 | refused | B57619: invalid write to stack R10 off=-520 size=8 | 177163 | 528 |
| aframe11 | refused | B111: invalid write to stack R10 off=-520 size=8 | 104 | 560 |
| aframe12 | accepted | — | 1499765 | 512 |

New B has 49585 instructions. Generation took 150.7 s. Ordered MIR has 288
bytes in 32 default objects and 224 bytes in 28 spill objects.
One new B was generated; one stock-verifier load ran in a two-vCPU, 2 GiB
KVM guest on spark-9773. The guest exited. No timing runs.

## Retained named-program counts

| Application/set | Before accepted | After accepted | New loads |
| --- | ---: | ---: | ---: |
| Tetragon frame set | 0/33 | 0/33 | 0 |
| Tracee original frame set | 0/11 | 1/11 | 1 |
| Tracee post-RWetOk and post-3Uazo3 | 0/2 | 0/2 | 0 |
| Tracee post-BGQq50, post-DtnFwf, post-3mXO9a | 0/3 | 0/3 | 0 |
| Tracee combined | 0/16 | 1/16 | 1 |

Counts retain predecessor/prompt refusals and replace post-NseALb with this
new result. Application-wide counts come from the coordinator census.
Before/after sources: aframe10-cohort-baseline-vlog.txt,
aframe11-added-baseline-vlog.txt and the aframe12 task prompt under
/workspaces/.agent-state/kprog-lanes/coordinator/cx/aframe12/prompt.md.

## Checks and next step

Twelve read-set checks, seven lifetime checks, and 116384 native C comparisons
of the production packed-tag operation passed. The latter covers all byte
values in all eight lanes with eight neighbor values and 100000 mixed words.
The staged production diff passed git diff --check and repository hooks.

Start the next task at current master. Generate the remaining Tetragon 33 and
Tracee 15 requests from the retained request tables and inherited pointer-addition
controls; load each newly generated B once. Begin with
kprog/arm64/arm64_sim_local_bpf.h:ARM64_SIM_L_SCALAR_STACK_INVALIDATE,
kprog/arm64/micro-prog/arm64_abi.py:color_stack_words, and
kprog/arm64/micro-prog/generate_micro_sim_proofs.py:render_program.
The accepted post-NseALb B is retained and does not need another load.

Raw generation, objects, input/result archives, guest log, scripts and digests
are under /workspaces/kprog-raw/aframe/aframe12-* and
gen-aframe12-word-invalidate/. summary.json names their SHA-256 values.
Compiler MIR is under /var/tmp/kprog-tmp/aframe12-mir/; the persistent stack
object listing is /workspaces/kprog-raw/aframe/aframe12-mir-stack.txt.

No blocker remains for post-NseALb. Remaining named requests require fresh
generation and per-program loads. Their P-side classification remains open.
