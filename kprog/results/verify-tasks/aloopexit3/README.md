# arm64 loop-exit candidate on the current generator

Run: aloopexit3, 2026-12-03 03:54-04:08 UTC.
Source: `3e3d6975e4d0d4bbf10c0c18ec97a73e21a17561` plus the
loop-exit candidate in `/workspaces/kprog-raw/aloopexit3/candidate.patch`.
The candidate applies the saved loop-exit branch ordering to the current master.
It follows design step 2: specialize the faithful interpreter to P, compile B,
and submit B to the stock verifier.

| Application scope | Before accepted | This candidate accepted | Coverage |
| --- | ---: | ---: | ---: |
| Tetragon named requests | 0/16 | 0/16 | 16/16 |
| Tetragon whole application | retained baseline 49/114 | unmeasured | 16/114 |

Before: 14 range-information refusals, 1 instruction-analysis-limit refusal,
and 1 ENOSPC result. After: all 16 newly generated B loads report
`number of funcs in func_info doesn't match number of subprogs` and
`processed 0 insns`. `outcomes.tsv` records every request and B SHA-256.
This result identifies a B-generation metadata problem; it does not classify
any request as P-side and does not establish a new range-checking outcome.

All 16 request inputs form three content-identical groups after normalizing
metadata JSON. B was generated for post-5sOQk2, post-EeZd6b, and post-Z9ztjU;
the other 13 requests reuse their group's newly generated B, with lineage in
`gen.json`. Each request has its own stock-verifier load and log.
Generation took 217.4, 4.1, and 96.7 seconds respectively. The first three
generation attempts recorded missing sparse-checkout dependencies; the task
added the existing include/source directories to its sparse checkout.

The complete post-EeZd6b diagnostic is in its committed log. The existing
512 MiB log-capacity wrapper reports `required=201`; there is no ENOSPC in
this load. The earlier ENOSPC run's downstream safety verdict remains open
because this candidate stops at function-info validation.

The B objects contain a `.text` function `arm64_sim_bpf_copy_scalar8` and
one entry function, with one BTF function-info record for each. All three
objects contain zero pseudo-call instructions and zero type-10 call
relocations. In post-EeZd6b the entry's B531 and B744 encode opcode 0x85,
source register 0, immediate -1, with no relocation at either instruction.
`post-EeZd6b-call-encoding.json` records those instructions and their
neighbors; the three `*-function-info.json` files record symbols and BTF.
The next compiler step is to preserve ordinary local function calls and their
metadata across `compile_simulator_backend`'s MIR stop/resume pipeline,
then generate fresh B before examining range propagation.

The earlier range cause remains in `post-5sOQk2-native-range.txt`: P at
0x1cc8 compares w23 with 1000 and at 0x1cd8 masks the same W register before
the load at 0x1cdc. The earlier B bounds comparison used a truncated value,
then reconstructed the index from the full-width scalar. Start range work
from these instructions once new B reaches instruction analysis.

Verification sources: checkout `3e3d6975e4d0d4bbf10c0c18ec97a73e21a17561`;
last kprog/verify commit `7af777daa2130dff6b77289e410a0e3e1cdbb473`.
The existing verify-b utility was built from this checkout, with its existing
512 MiB log wrapper. `verify-tool.txt` records source and binary hashes.
The Spark guest identity, Image, native-link and runner hashes are in
`logs/batch001-spark-identity.json`; guest kernel was `7.0.0-rc2+`.
The first guest batch used the prior generation-directory name and produced
zero verdicts and zero verifier loads; its empty archive remains in raw data.
After correcting the batch directory, all 16 requests loaded once. Verification
sources were unchanged. Performance remains frozen.

Acceptance gain is zero. The production candidate is saved and the task
worktree is dropped. This commit contains results only. Raw generation,
archives, request groups, B objects, logs, and candidate patch remain under
`/workspaces/kprog-raw/aloopexit3/`. Next session starts with the candidate
patch, `kprog/arm64/trusted_specializer.py`, and the outlined copy helper in
`kprog/arm64/arm64_sim_local_bpf.h`.
