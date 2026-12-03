# Producer ghost source migration

X86ProducerGhostSource matches the actual seven volatile stores: one shared tag word followed by six null-pointer locals. Its row domain is Fin 7 into Fin 19. The source identity and genuine surrounding 6/9-transition context cuts compile. X86ProducerAbiSource is marked noncomputable to rebuild against current exported identifiers; its original 187-assignment theorem compiles. Production code is unchanged.

Proof commit: c2931fbfd621617ef6d635243138580247b91d3a. Production +0/-0; library proof +19/-8.

X86ProducerGhostStore and X86ProducerGhostInitialize retain their old twelve-row contracts and have not been compiled in this step. The numeric tag-word read is not yet derived. Full dependency compilation and the 1,317-query suite remain pending.

Sixteen public closure queries pass without sorryAx or Lean.ofReduceBool. Existing CC.externalFunctionsSem and CC.inlineAssemblySem remain alongside propext, Classical.choice and Quot.sound. No new axiom.

| Module | Result | Seconds | Peak PSS KiB |
| --- | --- | ---: | ---: |
| X86ProducerAbiSource | pass | 4.92 | 1,812,073 |
| X86ProducerGhostSource | pass | 4.14 | 1,816,232 |

One compiler on CPUs 16-19 under the inherited memory guard; no cutoff. The formal36 prerequisite overlay was reused with freshly built AbiSource and GhostSource. First attempts located missing overlay linkage and stale ABI artifacts; logs and source hashes are retained.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

Focused diff review: two proof modules, +19/-8; exact original volatile builtin syntax and surrounding transitions; existing theorem statements preserved for the migrated source domain.

Start with kprog/formal/KProgFormal/ClightRefinement/X86ProducerGhostStore.lean: change Locals, type/size/name facts and write from Fin 12 assignments to the Fin 7 source rows (row 0 maps to source row 8; rows 1..6 map to source rows 2..7), all Mint64/Vlong zero. Use CC.Step.builtin and CC.VolatileStoreSem for the actual EF_vstore, preserving readbacks, separate-block frames, permissions and frontier. Account for the nonvolatile allocated-block premise from the real source environment. Then migrate X86ProducerGhostInitialize.lean: seven stores take 21 transitions and setup takes 36 (6+21+9). Derive the numeric Mint64 read at source row 8, carry it through provider/setup to HeaderViews/HeaderComplete, migrate downstream drafts, run the full dependency scan and retained 1,317-query suite. Pointer-valued unsigned-long ADD stays at its imported boundary.

No external blocker. Remaining proof work is the volatile store semantics, initializer composition, prefix read derivation, downstream migration and full scan.
