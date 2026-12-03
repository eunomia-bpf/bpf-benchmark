# Producer initial-prefix shared tag word

X86ProducerInitialPrefix.from_call now composes the actual ABI InternalRun sound closure and the seven-store Step2 setup closure. Its name-separation certificate uses seven ghost locals, and its result derives the numeric shared tag-word read for every allocated row-eight SourceLocal from ghostReads 0. ABI readbacks, ghost readbacks, typed context inputs, caller FrameBelow, permissions and allocation frontier are preserved.

Proof commit: 443927a4de1699f8c02c0dc85823d6f8ac60320c. Production +0/-0; library proof +10/-7.

Proof review: one library module, +10/-7; production +0/-0. The conclusion uses the imported Clight Step2 closure already used by the volatile initializer. No axiom or initialized-memory premise is added. The shared-word read follows from the existing initializer via allocation-binding uniqueness. All prior memory/frame guarantees remain. Closure axioms are propext, Classical.choice, Quot.sound, CC.externalFunctionsSem and CC.inlineAssemblySem.

Twenty-four public closure queries pass without sorryAx or Lean.ofReduceBool. No new axiom.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerInitialPrefix | pass | 6.39 | 1,867,410 |

One compiler on CPUs 16-19, two Lean threads, under the inherited 8 GiB guard; no cutoff.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

This completes the initial-prefix migration step. It does not establish a full dependency scan: downstream producer consumers still use the earlier tuple, indexed-run and local-row contracts. The retained HeaderComplete prerequisite artifacts used by the closure query are unchanged. The full scan including 353 blocked modules and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD remains at its imported boundary.

Start with X86ProducerFirstInput.lean and X86ProducerFirstInputPrefix.lean in kprog/formal/KProgFormal/ClightRefinement/. Recompile FirstInput against the new initial prefix, then migrate FirstInputPrefix.from_call from InternalRun 618 to CC.Star (CC.Step2 ge), compose run with enter.sound, and pass the derived tagWord conjunct unchanged. Next migrate X86ProducerRaxPrefix and X86ProducerGprPrefix: consume the added tagWord result, compose prefix closures directly rather than .sound, use Fin 7 ghost names and Fin 19 source rows, and preserve the shared-word read through provider Outcome.frame and store outside facts. Thread the read through later setup prefixes into HeaderViews/HeaderComplete. Then migrate remaining drafts, run the full dependency scan and the 1,317-query suite. Start with the /var/tmp/kprog-tmp/formal40/lean artifact overlay and this receipt run.py LEAN_PATH.

No external blocker. The next proof dependency is the first-input/provider consumer of the migrated initial prefix.
