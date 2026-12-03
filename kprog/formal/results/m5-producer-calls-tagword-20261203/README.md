# Producer call proof migration

Proof commit: b355c3f921e11bdff3017fff5571db262cae186d.

The two direct EntryReady importers, X86ProducerPushCall and X86ProducerSubCall, now build from current source. Each adds one noncomputable section declaration to match the imported source exports. The complete prior text, including all theorem statements and proof terms, is preserved after removing that one inserted line. Proof sources: +2/-0 across two modules; runtime production: +0/-0.

Both baseline source builds report dependsOnNoncomputable errors. Both migrated source builds pass. The eleven public theorem type and axiom queries pass on their fresh artifacts, with no sorryAx or Lean.ofReduceBool and no added axioms. The two target modules move from 0/2 to 2/2 successful source builds.

CPUs 16-19, two threads and the existing 8 GiB summed-PSS guard apply to each sequential invocation. Every invocation reports memory_cutoff=false.

| Build/query | Exit | Seconds | Peak PSS KiB |
| --- | ---: | ---: | ---: |
| X86ProducerPushCall-baseline | 1 | 15.00 | 4677805 |
| X86ProducerSubCall-baseline | 1 | 14.50 | 4684149 |
| X86ProducerPushCall-migrated | 0 | 26.78 | 4803889 |
| X86ProducerSubCall-migrated | 0 | 28.21 | 4803598 |
| closure | 0 | 1.60 | 1753358 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at e84a846521f37a477ecdd6f0b2dad7fd20c0f2d0 and the proof commit: named application modules under KProgFormal/ClightRefinement and their theorem/lemma declarations. They are independent of a complete dependency scan. counts.json records both commits and the scope.

Run compile.sh migrated from the repository root to build both target modules, using a fresh stage label if those logs already exist. run.py supplies the retained formal53 overlay before formal52 and predecessors. PublicQueries.lean contains all eleven queries. For a fresh overlay, create matching directories under /var/tmp/kprog-tmp/formal53/lean and symlink each retained formal52 artifact there, then unlink only each target olean symlink before building its current source. Build products stay under /var/tmp; raw logs, source hashes, patches and receipts stay here on the PVC. The kprog/verify tree is unchanged; this proof-only step performs zero stock-verifier loads and zero timing runs.

The next step is to compile KProgFormal/ClightRefinement/X86ProducerPushWidth.lean, X86ProducerSubEntry.lean and X86ProducerSubWidth.lean against /var/tmp/kprog-tmp/formal53/lean, following their downstream dependencies. Start from this receipt run.py, compile.sh and PublicQueries.lean. Then run the full dependency scan (including the earlier 353 blocked modules) and the 1,317-query suite, adapting coordinator/cx/formal16/topo-guarded.py and PublicQueries-final-source2.lean to current artifacts. The retained overlay is an import dependency set; it is not a completed current-source scan. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. This two-module migration step is complete.
