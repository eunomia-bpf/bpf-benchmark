# Helper and memory export migration receipt

Recorded 2026-12-03T20:21:17.173667+00:00. Source base: 40a2a9f26fa0c5937e1352c1abcd7f71e82f3fa4.
The six source changes below affect formal extraction, module packaging and
existing host oracles. Production interpreter changes: +0/-0. Proof statement
changes: +0/-0. Stock-verifier loads: 0. Timing runs: 0.

- `e82d85e1bdca90d32f3aade880ffabd233e89cbc` Export the x86 helper pointer facade through its shared statement body.
- `2fec66a20d1e6ae06dbaff45b65b825b104689bf` Supply stack offsets to the helper alias oracle.
- `b30b39296d48aa0fd6708b592d8d1cdbfdef4402` Export x86 memory reads with their caller-owned pointer facts.
- `653b444c88a300484a307182c941540300f5bfae` Migrate inline and memory oracles to native stack-relative values.
- `2d8b43e0932234b0da6dbbcf64c417f6448ccde3` Package the complete Arm64Program Clight export into sequential modules.
- `4000c888722e6b9a8af2bd80b6d5c0c7d9a258f0` Package the complete Arm64Addressing Clight export within the build cap.

X86Helpers and X86Memory execute READ_REG_PTR_INTO with their original state,
arena and capacity. Pointer materialization remains inside its original STACK
tag arm. The memory interface carries caller-owned facts; saved-value reads
and alias offsets call the existing X86Pointer exports. Every one of the 24
Clight source-export targets generates successfully. X86Helpers and X86Memory
compile in Lean, with full logs retained.

Arm64Program's complete 12,377,700-byte export contains 17,063 declarations in
17 sequential modules. Arm64Addressing's complete 22,844,484-byte export contains
20,497 declarations in 31 sequential modules. Both packaging receipts verify
byte-identical reconstruction of the original export. The pre-packaging
monolithic builds and checks reached the existing 8 GiB summed-PSS guard; each
attempt retains its own exit and peak record. The memory cap remains 8 GiB.

The existing helper oracle passes 5,832 paired registry comparisons and 20
alias/refusal executions in both native and adapter modes. Both inline modes
pass 580,608 register/profile/frame cases, 48,384 memory-source cases and 4,296
stack/fact cases. Native and adapter memory oracles pass 51,520 read/frame cases,
4,060 MOVBE frames, 896 store frames, 1,848 XMM frames, the guarded fault-prefix
probes and the conditional groups (CMOV 78,336; CMOVmem 77,568; SETCC 13,056;
SETCCmem 13,056). Host driver exits accompany their logs; per-mode child exits appear on the
adapter/program exit lines. All original attempts remain in raw records, including the
old absolute STACK fixtures and missing fact-reference observations. Input
fixtures now use the interpreter's stack-relative representation; expected
physical addresses, state/memory frames and first-fault prefixes are retained.

Current package validation uses CPUs 16-19, LEAN_NUM_THREADS=2, the existing
serialized compiler wrapper and the 8 GiB guard. Commands and environment are
in pack-addressing.sh and monitor.py. The local Lake Glob implementation maps KProgFormal.* to Glob.andSubmodules,
including the root and every submodule. Default lake build checks the full
refinement library; the queued duplicate explicit root command was removed.

- `lake build` after both packaging changes: pending; see active-processes.json and the raw driver log.
- `make check` after both packaging changes: pending; see active-processes.json and the raw driver log.
- Root and submodule closure is included in the default `lake build` above.

Source inventory: 2208 modules including the
root; 407 generated Clight modules;
1,778 ClightRefinement modules with 11,710 theorem/lemma declarations; 22 other
active modules with 140 declarations. These source counts are distinct from
complete-operation proofs. All application-named proof sources match their
task-start hashes.

| Application-named proof sources | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4717 | 568/4717 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Retained public source witnesses are O1=4, O2=1 and O4=1. All six exact source
hashes match obligation-recount.json. Their retained scopes include NOP cases,
a SUB saved-result boundary and link-source wire equality. Newly completed
O1/O2/O4 obligations are 0/0/0. The source-signature search and six directly inspected
representative scopes are in mature-step-candidate-scopes.json and
candidate-scope-review.json; that inventory is distinct from complete-operation
coverage. The current-source operation census and M5/M6
build closure remain open until the default full-root library build and requested check pass.

All 662 manifest-listed retired paths remain absent; additional legacy
source removals are 0. The 140 canonical simulator C headers remain. Export
packaging pruned 6 stale generated part files; exact paths and prior
hashes are in removed-generated-parts.json. All 1240 recorded frozen
source files match. Task-only compiler products were removed after use;
removed-compiler-products.json records their paths, sizes and hashes.

Next: Continue the existing /workspaces/kprog-raw/formal73/pack-addressing.sh full-library build and its scheduled make check. At 20:20Z the current compiler is PID 2914352 on kprog/formal/KProgFormal/ClightRefinement/Arm64NopDeclarations.lean (915 lines, vars/params and temps_0 through temps_127 declaration facts); the complete default lake build already includes the root and every submodule. Inspect /workspaces/kprog-raw/formal73/lake-addressed.log and its eventual lake-addressed.json before starting a new invocation. If the compiler reports a binding or memory boundary, start from that named theorem/module and its imported KProgFormal/Clight/Arm64Program export. After the complete library/check results, finish the operation-to-certificate census from mature-step-candidate-scopes.json and candidate-scope-review.json. The x86 helper/memory extraction, host-oracle migrations and both large-export packaging changes are pushed.

Active task processes and the observation time are in active-processes.json.
Expected finish: Full proof-library build and make check estimated around 2026-12-03 21:00Z, based on the continuing dependency-graph expansion; the finish depends on reached proof bindings. This is an estimate, not a timeout.
Raw run output remains under /workspaces/kprog-raw/formal73/ from creation.
