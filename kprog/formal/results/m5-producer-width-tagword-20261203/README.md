# Producer width proof migration

Proof commit: 4b0ee54c1dc486336e9a5347038668a6e5070278.

X86ProducerPushWidth and X86ProducerSubWidth each add one noncomputable section declaration before their namespace, matching the imported source constants. The complete original text, including theorem statements and proof terms, is preserved after removing that inserted line. X86ProducerSubEntry compiles unchanged. Proof sources: +2/-0 across two modules; runtime production: +0/-0.

Initial current-source builds at 52be35a0105c07a928e62e85adc6c55461049dc6 report a noncomputable dependency failure in PushWidth and missing PushWidth artifacts for SubEntry and SubWidth. Once PushWidth compiles, SubEntry passes and SubWidth reports its own noncomputable dependency failure. The two width modules move from 0/2 to 2/2 successful source builds; the three-module batch moves from 0/3 (one failure, two blocked imports) to 3/3. The intermediate width1 attempt placed the section inside the named namespace and failed its closing end; width2 places it before the namespace. Every attempt and its source patch is retained.

All seventeen public theorem type and axiom queries pass on the three fresh artifacts, with no sorryAx or Lean.ofReduceBool. PublicQueries.lean contains the queries. source-preservation.json records the original-text comparison. This is a scoped proof migration; the full dependency scan and the 1,317-query suite remain outstanding.

CPUs 16-19, two threads and the existing 8 GiB summed-PSS guard apply to each sequential invocation. All invocations report memory_cutoff=false. Fresh successful builds: PushWidth width2, SubEntry width2 and SubWidth migrated; closure-migrated checks those artifacts.

| Build/query | Exit | Seconds | Peak PSS KiB | Memory cutoff |
| --- | ---: | ---: | ---: | --- |
| X86ProducerPushWidth-baseline | 1 | 28.28 | 4726766 | False |
| X86ProducerPushWidth-width1 | 1 | 25.78 | 4727518 | False |
| X86ProducerPushWidth-width2 | 0 | 25.25 | 4726903 | False |
| X86ProducerSubEntry-baseline | 1 | 0.54 | 558310 | False |
| X86ProducerSubEntry-width1 | 1 | 0.51 | 421957 | False |
| X86ProducerSubEntry-width2 | 0 | 1.23 | 1812745 | False |
| X86ProducerSubWidth-baseline | 1 | 0.51 | 416155 | False |
| X86ProducerSubWidth-migrated | 0 | 13.44 | 4715619 | False |
| X86ProducerSubWidth-width1 | 1 | 0.57 | 436218 | False |
| X86ProducerSubWidth-width2 | 1 | 16.60 | 4719657 | False |
| closure-migrated | 0 | 1.25 | 1760809 | False |
| closure-width1 | 1 | 0.31 | 22107 | False |
| closure-width2 | 1 | 0.51 | 421891 | False |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the before and proof commits: named application modules under KProgFormal/ClightRefinement and their theorem/lemma declarations, counted directly from each git tree. They are independent of a complete dependency scan. counts.json records both commits and the scope.

run.py prepends /var/tmp/kprog-tmp/formal54/lean to the retained formal53 overlay and predecessors. The formal54 overlay was populated with per-file symlinks to formal53 artifacts, then the three target olean symlinks were removed and replaced by fresh builds. Build products stay under /var/tmp; raw logs, source hashes, patches and receipts stay here on the PVC. compile.sh builds all three current sources using a fresh stage label; finish.sh records the final SubWidth-only build and closure command. Run scripts from /workspaces/repository and give their stdin /dev/null. The kprog/verify tree is unchanged; this proof-only step performs zero stock-verifier loads and zero timing runs.

Next step: compile the direct downstream modules X86ProducerPushDispatch, X86ProducerSubDispatch, X86ProducerSubSetup and X86ProducerSubPrefix from current source against /var/tmp/kprog-tmp/formal54/lean, following their import order. Start from this receipt run.py, compile.sh and PublicQueries.lean. Create a fresh overlay from formal54 and remove only the target olean symlinks before compiling; migrate actual reported source failures while preserving theorem contracts. Then run the full dependency scan (including the earlier 353 blocked modules) and the 1,317-query suite, adapting coordinator/cx/formal16/topo-guarded.py and PublicQueries-final-source2.lean to current artifacts. The retained overlay is an import dependency set, not a completed current-source scan. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. This three-module compilation and two-width migration step is complete.
