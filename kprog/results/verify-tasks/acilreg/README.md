# arm64 Cilium map-value read-fault pointer types

Production change: the commit containing this receipt. Generation source parent: `60002b8890cffc74872e99031a23b27457820618`. Generation source: `60002b8890cffc74872e99031a23b27457820618` plus `candidate6.patch` in `records.tar.gz`.
Raw run: `/workspaces/kprog-raw/acilreg/`; translations: `gen6`; verdicts: `verdicts6`.
Verification tool revision: `7af777daa2130dff6b77289e410a0e3e1cdbb473`. `evidence.json` records the exact tool, kernel, P, metadata, proof and B identities.

The map-value read-fault null test consumes its pointer through the existing identity compiler barrier. This retains the typed address as the comparison operand. The pointer bits and null predicate are preserved. Design: `kprog/docs/design.md`, compilation step 2 specializes the faithful interpreter to P, compiles B and submits B to the stock checker.

| Application / requests | Before run | New B accepted |
|---|---:|---:|
| Cilium, recorded arm64 baseline | 10/27 | 25/27 |
| Cilium, task-entry census | 11 accepted, 5 refused, 11 pending | 25/27 |
| `post-Z1F4cY`, `post-jWjzAG` | 0/2 at `ae7e9d474b` | 2/2 |
| BCC, task-entry census | 23/23 | 23/23 |
| BCC `post-bjjUyD` | 1/1 | 1/1 |

The task-entry census is `kprog/results/verify-census-arm64/20261203T022510Z/`, receipt `f9f2e5db301a8055d11d93c2fb0db6b9799ae3fa`. Each of the 50 requests has newly generated B and one retained stock-checker load. Previously accepted requests lost: 0. The three affected-request verdicts are retained in the application total; their B was loaded once.

The earlier `gen5` null-tag candidate has Cilium 0/2 and BCC `post-bjjUyD` 1/1. Its patch, generation records and load logs remain in `records.tar.gz`. Earlier generation attempts ended before B loads when task dependencies were unavailable. `guest2.log` records the empty generation-error batch.

The first full-generation attempt encountered missing `bpf_helpers.h` after the shared libbpf checkout became empty. Dependency recovery restored the repository-recorded libbpf commit `caa25e0b72746fef7ea01497ece7db57187f132c`. The 38 compilation failures, recovery receipt, and original application log are retained. The 12 completed B objects were preserved; only requests without B resumed generation.

The application script's guest launch ended before any load because its inherited compiler virtual-address limit could not accommodate QEMU. The completion script starts the same 2 GiB guest with its normal address-space limit and skips the three retained verdicts. The first completion launch reached the guest but its tool path was outside the guest's shared mount, so it loaded no programs. The completion job then used the byte-identical verification-tool copy on `/workspaces`. Both launch logs and the recipe are retained.

Loads used the arm64 lab TCG guest. Spark1 and Spark2 SSH authentication declined. The guest uses the existing arm64 kernel/root and per-program verification utility. P, the checker, kernel, benchmark framework and frozen performance data are unchanged. `verdicts.tsv` lists request IDs, verdicts, first refusals, B indices, processed instructions and artifact digests. `records.tar.gz` retains generation records, compressed load logs and guest logs.

Next: the coordinator's master census attributes whole-corpus transitions to landed commits.
