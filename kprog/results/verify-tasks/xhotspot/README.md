# OTel partial-register stack-base conversion

The production change is `8719a02b79c87995621d1a8633eada8cfed32df7`, which keeps partial-register stack-base additions inside their STACK type arms. The header tested here and the committed header both have SHA-256 `19aa3b03b0a6abce2df2998131cb6c5b0d197428d2e17ecd76d7d6b1dea37d39`. The change contains four production additions and two deletions. It was already on master when this task checked landing.

Design: `kprog/docs/design.md`, compilation pipeline step 2, specializes the faithful ISA interpreter to P, compiles B, and submits B to the stock verifier. Both narrow register-write arms reuse the existing type-local 64-bit addition. Native instruction semantics and branch predicates are preserved.

## Per-program checks

| Scope | Before | Newly generated B |
|---|---:|---:|
| perf_unwind_hotspot | 0 / 1 | 1 / 1 |
| OTel baseline comparison | 2 / 14 | 7 / 14 |

The OTel baseline is the 2026-12-02 01:24Z run at `5645855f3c`, recorded in `kprog/results/verify-baseline-20261202/`. Its two acceptances, `tracepoint__sched_process_free` and `perf_unwind_php`, are both accepted in this run. The other accepted programs are `perf_unwind_hotspot`, `perf_go_labels`, `perf_unwind_v8`, `perf_unwind_dotnet`, and `perf_unwind_native`. Seven programs remain refused. `results.tsv` records every program separately.

The retained hotspot before-check generated at `e9d0bfd40b5b840144b41f04541f06d8fba139a6` has a 496-byte stack and refuses at B instruction 79768, a map-value-pointer addition with an unbounded scalar. The new hotspot B is accepted with a 488-byte stack and 108737 processed instructions. Both hotspot native proof objects have SHA-256 `4e3f34ddc272436d1de6e2244506f28ebf993b81e6d9f7479ea9d781beec7109`.

Native instruction `0x88c7` loads the `with_debug_output` address into RAX; `0x88f7` writes AL. The prior B moved a STACK-only native-base conversion onto this map-pointer path. The existing constrained addition retains the conversion inside its type arm. `native-instructions.txt`, `before-B.txt`, and `hotspot-comparison.json` retain the instruction and object evidence.

Generation used the xhotspot task worktree at `e9d0bfd40b5b840144b41f04541f06d8fba139a6` plus `source.patch`. The patch equals the production diff in `8719a02b79`. Shared build executable hashes are in `generation-build-identity.txt`. `programs.json` records every generation identity, object digest, verdict and verifier-log tail.

The verification tool is `kprog/verify` at `90eb95b995f2dd20e4f33995d7b83b62bc32ca9f`; `verify_guest.py` last changed at `8991e944c9c63730bac0b60e84d43ad8ffc7a415`. The tool hashes match the shared guest script used for the loads. Guests used 3 GB, two virtual CPUs, host CPUs 8-9, and one load per newly generated program. The 13 application-continuation programs used two concurrent loads and the baseline's recorded inner-map templates. Hotspot's accepted load is reused in the 14-program application count.

Raw output: `/workspaces/kprog-raw/xhotspot/`. Full new verifier logs are in `logs/`. The retained hotspot before-verifier log is `before-hotspot.log.gz`. Performance runs were frozen throughout this task. The next all-program count belongs to the coordinator's master census.
