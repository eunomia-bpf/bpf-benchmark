# arm64 OTel regression source diagnosis

Task base: `833db7fe87`. This step inspected retained source and artifacts;
new generation count is 0 and new stock-verifier load count is 0.
Production changes: 0. Raw evidence: `/workspaces/kprog-raw/aotelreg/`.

The requested `e1bc8f9c2d..069092a5cd` interval contains zero changes in
`kprog/arm64`, `kprog/x86`, `kprog/verify`, `kprog/trusted_service.py`,
`kprog/stock-path`, or `runner`. Its other changes are proof and receipt files.
The accepted artifact in receipt `151601bade` was generated from
`e9d0bfd40b` plus the ascalar candidate4 patch, before that patch was rebased
and landed as `e1bc8f9c2d`. The original ascalar receipt states this identity.
A generator bisect confined to the requested interval has no candidate commit.

For `post-4PVpCs`, both retained comparisons have identical native-input,
metadata and native-proof hashes. They also have identical kernel-image and
verify-b hashes. Their B hashes differ. `source-diagnosis.json` records the
hashes and source identities. The refused control B from `069092a5cd` is
statically equivalent in allocated sections and relocations to the aotelidx
final B, as recorded by `/workspaces/kprog-raw/aotelidx/base-comparison.json`.
The retained refusal is B3571, unbounded source memory access, after 2671
processed instructions. This diagnosis does not classify the cause as P-side.

The actual source comparison includes the changes between `e9d0bfd40b` and
`e1bc8f9c2d`, together with the original candidate patch. The stack-address
change `c14f4a5747` introduces a BPF-only volatile register-addition branch.
The ascalar candidate's address-opacity/C-addition change applies to the
original unconditional macro on its base; at the landed source it applies
only to the host branch, while the BPF branch retains the register addition.
This is a concrete difference between tested candidate and landed lowering.
The aaddress retained receipt also records `post-4PVpCs` accepted with its
stack-address patch alone on `e9d0bfd40b`. The joint lowering is a candidate
interaction to isolate; no single culprit is established by this step.

| Application | ascalar retained accepted | aotelidx retained accepted | Total | New loads |
| --- | ---: | ---: | ---: | ---: |
| OTel | 5 | 5 | 6 | 0 |

In these retained records `post-4PVpCs` changes accepted to refused and
`post-BxGDlf` changes refused to accepted; the other four stay accepted.
`programs.tsv` gives the six request verdicts. These are historical task
counts; this step produces no new application census.
The accepted load script commit is `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`;
the refused load script commit is `7af777daa2130dff6b77289e410a0e3e1cdbb473`.

Next: isolate the combined stack-address/scalar-stack lowering on current
master in a fresh task worktree, generate a new B for `post-4PVpCs`, and load
that new B once. If it gains, generate and load all six OTel requests,
including `post-BxGDlf`, before landing. Start from
`kprog/arm64/arm64_sim_local_bpf.h` at `ARM64_SIM_L_STACK_PTR_INTO`, the
ascalar candidate4 patch, and the source identities recorded here.


## aotelreg2 candidate load

Base: `d815781d6ce6bc5882a4b7d4bb56de33e2795c8d`. Verification tool commit:
`7af777daa2130dff6b77289e410a0e3e1cdbb473`. New generations: 1; stock-loader loads: 1.
The candidate uses the existing C stack-pointer addition with the arena-base
provenance barrier, exposing the offset to LLVM alongside the scalar cache.
The tested patch also records root-relative source identity paths for shared
libbpf headers. Both changes remain unlanded.

| Application / requests | Retained accepted | New candidate accepted | New loads |
| --- | ---: | ---: | ---: |
| OTel / all six | 5/6 | not measured | 1 |
| OTel / post-4PVpCs | 0/1 | 0/1 | 1 |

`post-4PVpCs` was refused before instruction analysis: "number of funcs in
func_info doesn't match number of subprogs". Processed instructions: 0;
B instruction index: unavailable. The B instruction/range interaction remains
open. This result does not classify the cause as P-side. The other five
requests, including `post-BxGDlf`, were not loaded in this step.

The sparse-worktree build attempts first stopped on absent wire/loader
headers, absent libbpf headers, and the shared-header source identity path.
Their records are retained in `candidate-aotelreg2-evidence.tar.gz` with
the exact tested patch, B/proof hashes, generation log, and load log.
Raw output: `/workspaces/kprog-raw/aotelreg/candidate-aotelreg2/`.

Next: inspect B ELF subprogram records and `.BTF.ext` function metadata,
repair generation metadata, then generate and load a new B once. Continue
the stack-address/scalar-cache interaction and check the other five OTel
requests before landing. `result-aotelreg2.md` names the exact start files.
