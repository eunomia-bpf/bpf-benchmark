# Producer array-tag store migration

Proof commit: 46385e0efdf931e8222f39159184c434ba44a46f.

Proof review: one library module, +7/-5; production +0/-0. All sixteen tag-byte targets use the actual array-cell lvalue and its existing source-layout address theorem. Both localType annotations match Fin 19. A noncomputable section permits the source-extracted expression constants. The store theorem retains its existing permission, loadback, disjoint-row and frame contract; no premise or axiom is added.

X86ProducerGprStore: pass; 5.51 seconds; peak PSS 1,839,643 KiB. CPUs 16-19, two threads, 8 GiB guard; no cutoff.
39 public axiom queries pass without sorryAx or Lean.ofReduceBool; no new axiom.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

This focused check rebuilds X86ProducerGprStore and queries its write theorem against the new artifact. Thirty-eight other queries use retained dependency artifacts, including the predecessor array-address proof. These checks do not establish downstream source compilation. RaxReturn, RaxPrefix and GprPrefix migration, the full dependency scan including the 353 previously blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

Start from KProgFormal/ClightRefinement/X86ProducerRaxReturn.lean and X86ProducerGprStore.lean. The store target now matches the source array lvalue, but returned still treats the original Sloop as a straight assignment. Support its assignment continuation under Kloop1, compose the actual Ssequence entry, Sloop entry, assignment, skip/backedge, Sbreak exit and outer sequence exit, and derive the transition count from that source execution. Compile RaxReturn using this run.py and /var/tmp/kprog-tmp/formal44/lean. Then migrate RaxPrefix and GprPrefix with the retained pending-rax-consumers.patch as an unvalidated draft, threading tagWord and row-eight reads through Outcome.frame. Rebuild downstream modules before the full scan and query suite.

No external blocker. The next dependency is the actual one-shot-loop execution.
