# Producer volatile ghost store proof

X86ProducerGhostStore now proves the actual seven volatile ghost stores: one shared tag word and six null-pointer locals, using their Fin 7 source mapping and Mint64/Vlong zero. The complete original x86 program supplies a kernel-checked global-qualifier certificate, deriving the nonvolatile-block rule without an added premise. Imported CC.Step.builtin and CC.VolatileStoreSem perform the real memory store. Readbacks, name-derived local separation, all-other-block frames, caller frame, access permissions and allocation frontier are retained.

Proof commit: a59850567adf6f84936dbbcfb5c9d7f4e0e9d819. Production +0/-0; library proof +105/-32.

The public store result uses the imported CC.Star (CC.Step2 ge) relation because InternalState explicitly excludes every Sbuiltin. Its proof has three explicit transitions. InternalState and InternalRun are unchanged. X86ProducerGhostInitialize still has the inherited twelve-row/InternalRun contract and needs migration; no initializer or full-scan completion is claimed.

Nineteen public closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain alongside propext, Classical.choice and Quot.sound. No new axiom.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerGhostStore | pass | 8.41 | 1,941,482 |

One compiler on CPUs 16-19 under the inherited 8 GiB memory guard; no cutoff. Prerequisites use the retained formal37 overlay. The full dependency scan and 1,317-query suite remain pending.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

One proof module reviewed: +105/-32. The seven-row source mapping is imported unchanged; the original EF_vstore is executed without replacement. The tag array address and six pointer-local addresses evaluate to their allocated blocks. Actual program global qualifiers derive the volatile-store nonvol rule. The stock Step2 closure replaces the inapplicable InternalRun certificate; all memory guarantees remain. No new axiom or production change.

Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerGhostInitialize.lean. Change run_rows and both public theorems from Fin 12 to Fin 7 and from InternalRun to CC.Star (CC.Step2 ge), using star_trans and to_ghosts.sound/after_ghosts.sound. Seven stores execute 21 explicit transitions, and the surrounding 6/9 context transitions make 36; the closure itself has no transition-count index. Retain every readback, Outside frame, FrameBelow, access and frontier guarantee. Specialize the final read to ghost row 0, whose source row is 8, to derive the numeric Mint64/Vlong-zero tag-word read. Then carry it through provider/setup to HeaderViews/HeaderComplete, migrate downstream drafts and any consumers requiring InternalRun, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. The next proof dependency is initializer composition through volatile builtins.
