# aframe16: arm64 frame value groups and live MIR allocations

Checkpoint: 2026-12-03T07:16:53.990082+00:00. Production changes: zero. New verifier loads: zero.
Verification-tool commit for the inherited generation: c6db3ef927932077af2c9cbe7b9507c483d222f9.
The retained named counts are Tetragon 0/33 -> 0/33 and Tracee 1/16 -> 1/16.
The accepted predecessor request is Tracee post-NseALb. Application-wide counts
come from the coordinator census. This receipt records a diagnosis step.

## Baseline first-write groups

vlog.py summarized all 48 retained logs before inspection. Of these, 43 first
refusals are stack writes, three pointer additions, and two range accesses.
The table classifies the value written at the first refused instruction.
It does not identify every slot below -512 in every program.

| Value at the refused write | Tetragon | Tracee | Total |
| --- | ---: | ---: | ---: |
| Saved context | 14 | 0 | 14 |
| Scalar offset or value | 16 | 2 | 18 |
| Map-derived pointer | 2 | 2 | 4 |
| Helper result | 1 | 0 | 1 |
| Shifted tag word | 0 | 3 | 3 |
| Zero value, slot role unresolved | 0 | 3 | 3 |

summary.tsv contains all 48 request IDs, run IDs, B indices, processed counts,
refusals and value groups. refusal-context.txt.gz contains at most 22 preceding
lines per refused stack write, plus selected earlier register definitions.
The three zero-valued writes are post-3almT5, post-zL9Ezm and post-j1Jnx6.
The evidence identifies no first refusal as a copy-buffer write or as saved
helper arguments. A helper result is distinct from saved helper arguments.
The saved context, scalar, map-derived pointer and helper-result groups total
37 B value spills; the logs alone do not map them to individual P registers.
No request has been classified as a P-side defect.

## Live MIR allocation diagnosis

The baseline gen-head artifacts point to removed /var/tmp/kprog-tmp/vfarm2
scratch files. All 43 matching baseline MIR paths are absent. Exact baseline
slot categories and final offsets cannot be reconstructed from those tables.
The following records instead describe the six still-running compilations;
they are tied to their source commits and MIR hashes in active-mir-summary.json.
MIR offsets are zero before prologue/frame layout. Byte totals sum stack
objects, and are not a loaded-B stack-depth measurement.

post-3JT6pR: 65 default objects total 1064 bytes, and 30 spill slots total
240 bytes (1304 bytes of objects). Generated C defines 62 pointer cells
(496 bytes), STACK_BYTES=496, and no STACK_PAYLOAD_WORDS override.
The header's fallback allocates another 62-word payload array (496 bytes).
The MIR has a 496-byte object, a 64-byte tag object, and 63 eight-byte objects.
The declaration accounting is 496 bytes of pointer cells + 496 payload +
64 tags + 8 scratch + 240 spills. These are auxiliary representations in B.
The generated entry's full payload allocation follows payload_offsets=None
at generate_micro_sim_proofs.py:1322; read-set and alias analysis are the
next source of evidence for reducing that allocation while preserving P.

post-7Jk1zZ, post-JJoagQ, post-BZEDvA and post-HE6rjy: each has 30 default
objects (272 bytes) plus 65 spill slots (516 bytes), totaling 788 bytes.
Generated C has STACK_BYTES=288, 27 pointer cells and PAYLOAD_WORDS=1.
The 40-byte MIR object is tag storage; the default objects also contain 29
eight-byte cells. Payload storage is already compact in these requests.
Their remaining large allocation component is the LLVM spill set.
post-7d0EC6 is the second live process-event compilation; its full object
accounting is included in active-mir-summary.json.

## Handoff

Six inherited llc processes continue; no duplicate generation was started.
The existing laptop cx/aframe14/transfer.ps1 was run from cx/aframe15 to reuse
its transfer markers; pack-ready.py found no new B. No retained B was reloaded.
The source worktrees remain /var/tmp/kprog-worktrees/kprog-aframe13
(deadline 2026-12-03T09:15:44Z) and kprog-aframe14 (09:38:32Z).
Preserve their processes and source worktrees.

Exact next step: poll /workspaces/kprog-raw/aframe13/generation.log and
/workspaces/kprog-raw/aframe14/gen/*/gen.json, then run the existing transfer.ps1
from cx/aframe15. Summarize each newly loaded B with vlog.py and read its
refusal context. For the next frame change, start at generate_micro_sim_proofs.py
render_program, arm64_abi.py collect_layout/color_stack_words, and
arm64_sim_local_bpf.h:313-386. For post-3JT6pR, identify the native instruction
that makes payload_offsets unknown and the stack-read set conservative;
for the filter pair, use the saved MIR spill records to inspect live ranges.
Check afuncm2's result and master before creating the next worktree. No afuncm2
result was present at this checkpoint. The standard checker and frozen P are unchanged.

Raw records and diagnosis scripts: /workspaces/kprog-raw/aframe16/.
