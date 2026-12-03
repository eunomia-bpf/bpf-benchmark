# SUB proof migration and complete dependency closure

Baseline: 143f9a578fd104df2584b6bd69de256ef8049378. Receipt source head: 17f1d2d4b3646287dc765f1158624dbcf3da86eb.
Runtime production changes: 0 lines. Proof changes: +161/-155 across 22 source files.
All 22 changed sources have matching successful current-source compiler receipts in changed-source-evidence.json.

The undefined-temporary certificate now follows all seven current ALU_IMM declaration chunks. The kernel checks its exact equality to createUndefTemps and its original parameter binding. SUB operand, arithmetic and flag continuations use the current noncomputable source exports. The old-CF read and all six flag stores use actual header offsets 80/88/96/104/112/120. The SF/OF source bodies are current chunks 68/69, and the AF field proof uses the current 8-byte value record. Exact source steps, byte readbacks, caller frames and memory frames remain in their checked statements. Pointer-valued unsigned-long ADD stays at its imported boundary.

## Commits

- a823c0941b983266f1a71e9a6299211ebcd6d968 Build SUB undefined temporaries from all seven exported chunks
- fdd1c69f161b06ad82120b8d3113126d0a1b479b Align SUB lhs return definitions with current source exports
- 36d5bfe21ffe98eb6347e715bb4556ed8efeab4b Migrate SUB immediate call and operand bindings to current exports
- ef410cfbf3aa56e16c5d75b39120947fef6cdc13 Carry current SUB arithmetic exports through result and flag entry proofs
- 55687facae9697cf4a852836fa3fd16664eb2e45 Use the current header CF pointer offset in SUB flag reads
- 04fd0ff7273c0433f4f031460860271efef86a2a Migrate SUB flag selection and mask proofs to current exports
- bc57c8b273ab277b641e6986d6cf2ae0799c38c2 Migrate SUB mask and sign helper continuation proofs
- 5ef1385856ba000db9889049e7c5905c5169faef Align SUB CF and ZF stores with current header layout
- 7861b3c0d1c68a5acb9508eb9aa65f3ea5e43f6e Align SUB SF source chunk and header address with current export
- c411ae9686687786221aebc2faa6493e7ecb9158 Align SUB OF and PF stores with current source and header layout
- 17f1d2d4b3646287dc765f1158624dbcf3da86eb Align SUB AF field layout with the shared-word value record

## Application source inventory

Application-named ClightRefinement source modules and theorem/lemma declarations, including private declarations:

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4717 | 568/4717 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

## Dependency scans

The session inherited 34 failed or blocked modules. The earlier migration handoff recorded 353 blocked dependents. The completed scan accounts for every one of the 2168 local modules.

| Scan | Local modules | Compiler attempts | Successful attempts | Failed modules | Failed or blocked | Reused modules |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| scan-summary-first.json | 2168 | 20 | 12 | 1 | 17 | 2139 |
| scan-summary-second.json | 2168 | 23 | 11 | 1 | 5 | 2152 |
| scan-summary-third.json | 2168 | 6 | 2 | 1 | 2 | 2164 |
| scan-summary.json | 2168 | 1 | 1 | 0 | 0 | 2167 |

## Closure queries

- public-1317: exit 0, 1317 printed axiom closures; forbidden closure axioms [].
- scoped-public: exit 0, 110 printed axiom closures; forbidden closure axioms [].

Every query retains its complete printed theorem type and imported axiom closure. The scoped suite covers 110 public declarations in the 22 migrated providers. The final scan and query invocations ran after their required provider builds. Compiler invocation JSON files retain source hashes, patches, outcomes and peak process PSS. Runs use CPUs 16-19 and -j2 under the inherited 8 GiB process-PSS guard.

Verifier loads: 0. Timing runs: 0. Verification-tool tree at receipt source head: 4e6f7d2c60fdf6a0a61a16d28b57414745bc4d3f.

## Completion and exact next step

The assigned migration, complete dependency scan and 1317-query closure suite are complete. The final scan built KProgFormal, reused 2167 source-matched local dependency modules, and recorded zero failed or blocked modules. The full suite printed 1317 axiom closures and the scoped suite printed 110; both exclude sorryAx and Lean.ofReduceBool. All 22 modified proof sources are committed and pushed. Runtime production source changes total zero lines.

Next: the coordinator can consume scan-summary.json, closure-summary.json and changed-source-evidence.json as this migration's completed receipt and select the next research task. Further whole-program correspondence remains the worklist in kprog/docs/todo.md. The formal build overlay is /var/tmp/kprog-tmp/formal69/lean, followed by formal68 and its predecessor overlays. For any later proof change, start from this committed formal source and run.py, compile.sh, scan.py and PublicQueries1317.lean in this result directory.

Blockers: none. Background processes: none. Expected finish time: completed.
