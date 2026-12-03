# Producer shared tag-word initialization

X86ProducerGhostInitialize now composes all seven actual volatile ghost stores with CC.Star (CC.Step2 ge). The two context assignments, seven stores and three following assignments reach the original provider suffix. Every ghost readback, Outside frame, caller FrameBelow, permission map and allocation frontier is retained. The new tag_word_read theorem transfers row-zero Mint64/Vlong-zero readback to any SourceLocal witness for original row 8, using uniqueness of the actual allocation environment binding.

Proof commit: 52291414708d238a6781e6cfc2f7d6684c6e468e. Production +0/-0; library proof +27/-12.

The relation is the imported Clight Step2 closure, which admits the original volatile builtins; InternalRun and InternalState are unchanged. The seven stores have 21 explicit transitions and surrounding context has 6+9; the closure carries no step-count index. The retained HeaderComplete prerequisites in the overlay are unchanged build artifacts. No complete dependency scan or full-suite result is claimed.

Twenty-two public closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain alongside propext, Classical.choice and Quot.sound. No new axiom.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerGhostInitialize | pass | 3.56 | 1,795,219 |

One compiler on CPUs 16-19, at most two Lean threads, under the inherited 8 GiB memory guard; no cutoff. Full dependency scan and 1,317-query suite remain pending.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

Proof diff reviewed: one module, +27/-12; production +0/-0. List induction composes the actual store certificates and preserves earlier readbacks using derived local separation. Existing prefix/suffix InternalRun certificates are converted with their sound theorem. The tag read introduces no independent initialized-memory assumption: its premise is the row-zero read already returned by initialization. No new axiom, runtime check, source transformation or verifier change.

Start from kprog/formal/KProgFormal/ClightRefinement/X86ProducerInitialPrefix.lean. Its from_call theorem still uses InternalRun ge 613 and Fin 12: migrate it to the Step2 closure with star_trans abiRun.sound setupRun and seven ghost names, retaining ABI readbacks and all frame/access/frontier guarantees. Use X86ProducerGhostInitialize.tag_word_read with ghostReads 0 to obtain the shared numeric tag-word read for any allocated row-8 source. Carry that fact through the provider/setup consumers into X86ProducerHeaderViews and X86ProducerHeaderComplete. Then migrate remaining downstream drafts, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD remains at its imported boundary. Start with the formal39 artifact overlay at /var/tmp/kprog-tmp/formal39/lean and the formal39 run.py LEAN_PATH; raw scripts and logs are in this receipt directory.

No external blocker. The next proof dependency is the initial-prefix consumer of the migrated initializer.
