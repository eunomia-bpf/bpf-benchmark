# Producer array-tag address proof

The actual original array-cell tag target evaluates to byte 16*i+8 in the allocated GPR object for every index i below sixteen. Source union/cell layouts and the actual unsigned-byte narrowing determine the address.

Proof commit: 1286fad2d229e8c54fe6e892697ae065394ec5a7.

Proof review: one library module, +21/-0; production +0/-0. The theorem evaluates the actual exported array-tag lvalue for every Fin 16 index using the existing source-built composite environment. The existing named-field theorems and source certificates are unchanged. No premise or axiom is added. The finite arithmetic fact is local to this theorem.

X86ProducerGprAddress: pass; 51.56 seconds; peak PSS 2,610,578 KiB. CPUs 16-19, two threads, inherited 8 GiB guard; no cutoff.
38 public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

This focused check rebuilds X86ProducerGprAddress and checks its five public theorems against that new artifact. Thirty-three other queries use retained dependency artifacts. These checks do not establish downstream source compilation. GprStore, RaxReturn, RaxPrefix and GprPrefix migration, the full dependency scan including 353 previously blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD remains at its imported boundary.

Start from KProgFormal/ClightRefinement/X86ProducerGprStore.lean: replace tagTarget/tag_address by arrayTagTarget/array_tag_address and migrate localType from Fin 24 to the actual Fin 19 source rows. Rebuild it using this run.py with /var/tmp/kprog-tmp/formal43/lean. Then compose the real Sloop entry, assignment, skip/backedge and Sbreak exit in X86ProducerRaxReturn.lean, deriving its transition count from the actual source. Continue RaxPrefix and GprPrefix with the predecessor pending-rax-consumers.patch as an unvalidated draft; thread tagWord and preserve row-eight reads via Outcome.frame. Rebuild downstream modules before the full scan and query suite.

No external blocker. The next dependency is the real array-tag store and one-shot-loop execution.
