# Producer dispatch and setup proof migration

Proof commit: 29b41bb784626054803b705ae1f2e9c88452a03f. Baseline commit: 01c1f1ef13cbb1e3a4fc610caffc86fb71504ec7.

X86ProducerPushDispatch, X86ProducerSubDispatch and X86ProducerSubSetup carry noncomputable sections for their imported producer definitions. SubSetup.start and SubSetup.cachedStart are explicitly noncomputable. Removing those annotations recovers every original source byte, including every theorem statement and proof body; source-preservation.json records the comparison. X86ProducerSubPrefix compiles unchanged. Proof diff: +8/-2 across three modules. Runtime production diff: +0/-0.

The four-module batch moves from 0/4 successful current-source builds (two dispatcher failures and two blocked imports) to 4/4. After the dispatcher migration, SubSetup exposes noncomputable dependencies and Lean executable-code compiler errors. The section-only SubSetup attempt returns exit 0 and emits an artifact with ten PANIC diagnostics. Explicitly marking its two state definitions noncomputable produces a fresh artifact with no errors or PANIC diagnostics. Every attempt and log is retained.

All 15 public theorem type and axiom queries pass on the fresh four target artifacts. Their closures contain no sorryAx or Lean.ofReduceBool. PublicQueries.lean contains all 15 query pairs. The full dependency scan and 1,317-query suite remain outstanding.

CPUs 16-19, two threads, sequential invocations and the retained 8 GiB summed-PSS guard apply. Every invocation reports memory_cutoff=false. The final successful source builds are PushDispatch-dispatch, SubDispatch-dispatch, SubPrefix-dispatch and SubSetup-explicit; closure-explicit checks their artifacts.

| Build/query | Exit | Seconds | Peak PSS KiB | Memory cutoff |
| --- | ---: | ---: | ---: | --- |
| X86ProducerPushDispatch-baseline | 1 | 5.62 | 2173104 | False |
| X86ProducerPushDispatch-dispatch | 0 | 5.87 | 2175929 | False |
| X86ProducerSubDispatch-baseline | 1 | 3.58 | 1986968 | False |
| X86ProducerSubDispatch-dispatch | 0 | 3.62 | 1986232 | False |
| X86ProducerSubPrefix-baseline | 1 | 0.53 | 431765 | False |
| X86ProducerSubPrefix-dispatch | 0 | 1.19 | 1775767 | False |
| X86ProducerSubSetup-baseline | 1 | 0.30 | 11677 | False |
| X86ProducerSubSetup-dispatch | 1 | 3.50 | 1877418 | False |
| X86ProducerSubSetup-explicit | 0 | 14.42 | 4775823 | False |
| X86ProducerSubSetup-migrated | 0 | 15.67 | 4776849 | False |
| closure-explicit | 0 | 1.23 | 1806459 | False |
| closure-migrated | 0 | 1.20 | 1781601 | False |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Application counts are source inventory from the baseline and proof git trees, counting application-named ClightRefinement modules and theorem/lemma declarations including private/protected declarations. They are independent of full dependency-build status. counts.json records both commits and the scope.

The dependency overlay is /var/tmp/kprog-tmp/formal55/lean. It was populated with per-file symlinks to formal54; the four target olean links were replaced by fresh builds. Compiler products remain under /var/tmp. Raw logs, source hashes, patches and receipts live here on the PVC. run.py prepends formal55 to the retained predecessor overlays and applies the existing resource guard. Run compile.sh with a fresh stage label to build all four current sources, then check PublicQueries.lean through run.py. finish-explicit.sh records the last SubSetup build and closure invocation. Scripts run from /workspaces/repository with stdin /dev/null.

The kprog/verify tree is unchanged. This proof-only step performs zero stock-verifier loads and zero timing runs. Pointer-valued unsigned-long ADD remains at its imported boundary.

Next step: compile the direct consumers X86ProducerPushBody, X86ProducerSubBody, X86ProducerSubAllocated and X86ProducerSubReadSite from current source in dependency order against formal55. Start from this run.py, compile.sh and PublicQueries.lean; make a fresh dependency overlay and replace only target olean symlinks. Migrate actual reported proof-source failures while preserving theorem contracts. Continue to the full dependency scan, including the earlier 353 blocked modules, and the 1,317-query suite using coordinator/cx/formal16/topo-guarded.py and PublicQueries-final-source2.lean adapted to current artifacts. The retained overlay is an import dependency set, not a complete current-source scan.

No external blocker. This four-module compilation and proof migration step is complete.
