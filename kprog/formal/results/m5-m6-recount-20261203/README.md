# Formal migration closure audit

Baseline: see baseline-head.txt. This session changes zero production lines and
zero proof statements. It recounts the current source inventory, checks the
retirement manifest, inspects public theorem scopes and executes both requested
whole-package entries. M5 and M6 closure is blocked by the current source export.

## Commands and counts

Run `python3 kprog/formal/results/m5-m6-recount-20261203/recount.py` from the
repository. It produces source-counts.json, application-counts.json,
legacy-retirement-audit.json and frozen-after.json. The source count is 2,168
local modules including the root: 1,778 ClightRefinement modules with 11,710
source theorem/lemma declarations, 22 other active modules with 140 such
declarations, and 367 Clight export modules. Private declarations are included.
These are declaration inventories, not completed operation or application proofs.

| Application-named ClightRefinement source | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4717 | 568/4717 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

## O1, O2 and O4

The M5 instruction is actual exported-handler refinement against LNSym and
x86lean. Its completed coverage cannot be obtained by counting modules or Lean
declarations. The old 75/74 operation table and 22 linking rows are explicitly
historical in docs/archive/todo-history-20261122.md:2031-2042. The current
README.md:217 retains 149 universal handler/dispatcher-step goals, and its SUB
writeback/release/return remains open at line 233. The successful predecessor
scan establishes module closure over the retained exports, not completion of
those semantic goals or successful regeneration from the current C headers.

The current public scopes were checked directly, using ScopeQueries.lean:

- O1: complete x86 NOP call, AArch64 NOP register and flag observations, and
  retained x86 producer SUB saved-result correspondence. The latter reaches
  the numerical body result, before writeback/release/return.
- O2: the actual x86 generic dispatcher's NOP case, with real width/helper
  bindings. Its statement quantifies that case rather than every operation.
- O4: the extracted link-source wire equality. Final executable-image,
  platform, relocation and whole-program relations remain separate interfaces.

obligation-witnesses.json names the exact six declarations and their source
hashes and scope. The successful public query prints all six types and axiom
closures; it exits 0 and contains neither sorryAx nor Lean.ofReduceBool.
A namespace typo in the initial query is retained as its failed attempt.
No new complete O1, O2 or O4 obligation is proved in this session (delta 0/0/0).
A replacement closed-operation census remains unfinished: current C export
fails before Lake can bind the retained proof library to the current source.
No numerical coverage is inferred from the 11,850 declarations or six witnesses.

## Retirement audit

All 662 paths in results/legacy-retirement/deleted.json are absent: 233 old
proof modules, 140 generated Lean contracts, 140 JSON contracts and 149 legacy
generators. contracts/, KProgFormal/Refinement/ and tools/mutations/ contain
no remaining files. No additional obsolete source in those categories was
found and no removal was performed.

The 140 generated/*.h files remain canonical directly edited simulator C,
as their README states. The two KProgFormal/Generated/NativeLink*.lean files
remain imported by NativeLinkSourceProducer and NativeLinkSourceRefinement;
their extractor tools implement the retained source-binding route. They are
not the removed JSON-contract implementation. remaining-route-inventory.json
records their hashes and active users. Final M6 closure still requires the
passing build stipulated by the task. All 1,240 recorded frozen source files
remain byte-identical to this session's starting bytes (frozen-after.json).

## Whole-package validation and blocker

The exact commands/environment are in lake-build.sh and make-check.sh. They
use CPUs 16-19 and LEAN_NUM_THREADS=2. The existing formal11 compiler wrapper
serializes Lean compiler processes; no extra compiler workers were started.

- `lake build`: exit 1; Clight generation reports 30 duplicate labels in
  c/Arm64CiliumCaller.c. Lake stops at KProgFormal/clightSources before Lean
  module compilation.
- `make check`: exit 2 with the existing Rust toolchain paths and homes set.
  The exact-name resolver command exits 0 with 0 selected tests and 24 filtered
  tests, then Lake fails at the same 30-label Clight error. Later check recipes
  do not run. Initial missing-time/PATH/Rust-home attempts are also retained.

kprog/arm64/arm64_sim_local_bpf.h:2851-2858 expands
ARM64_SIM_A64_JCC_BACKWARD in both arms of ARM64_SIM_A64_JCC_IMPL with the same
ID. The ordinary C implementation defines a function-scoped fallthrough label
in each expansion, yielding duplicate names even with a constant condition.
The first failure is __a64_sim_jcc_fallthrough_70. build-blocker.json and the
whole-package logs retain all 30 refusals.

The task explicitly permits proofs only and prohibits production-code changes.
The production branch macro needs its own correction and source-export/proof
migration; an extraction override here would change what the proofs execute.
No production macro, frozen source, extraction input, checker or benchmark was
changed. Verifier loads: 0. Timing runs: 0. All finite commands have ended.

Next: correct the ordinary-C duplicate-label expansion starting at the named
ARM64_SIM_A64_JCC_IMPL and BACKWARD definitions, preserving its actual branch
semantics; regenerate Clight through the existing make target; migrate any
changed AST bindings; complete the O1/O2/O4 operation-to-certificate census and
rerun lake build plus make check. This receipt preserves the exact next inputs.
