# Stack-base return and provider shared tag-word migration

Proof commit: e6de620a653223d66e734fff2339a0733fc876c8.

Two proof modules, +20/-8; runtime production +0/-0. Native-base ownership uses local 9, noncomputable sections match imported AST definitions, and the provider Result explicitly preserves the shared tag-word Mint64 load at local 8. The proof derives block separation from original source-local ownership and composes the actual provider frame with the native-base store. All prior output observations and provider inputs remain. No theorem input premise or axiom is added.

Two source builds pass; five fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ProducerStackBaseReturn | 1.47 | 1,799,297 |
| X86ProducerStackBaseProvider | 1.48 | 1,834,053 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

Two return/provider modules build from current source; five fresh axiom queries use those artifacts, including a kernel-checked theorem that the initialized shared-word zero read survives the provider. Other imports use retained predecessor artifacts. The full dependency scan, including the 353 modules blocked in the earlier scan, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

Start at KProgFormal/ClightRefinement/X86ProducerContextSetup.lean and X86ProducerEntryReady.lean. Source-build the context setup dependency before composing EntryReady with the migrated StackBaseProvider and StackBasePrefix. EntryReady still names Fin 24 locals, native-base local 14, return local 23 and twelve ghosts; migrate to Fin 19, local 9, local 18 and seven ghosts. Bind the shared-word observation added by StackBasePrefix.from_call, preserve it through stack.shared_word and final context setup, and expose it in the reached entry contract. Follow downstream imports before the full dependency scan and retained 1,317-query suite. Use this receipt run.py with /var/tmp/kprog-tmp/formal50/lean; retained imports link to formal49. Unlink only target olean symlinks before source builds.

No external blocker. The completed step ends here; downstream source migration continues next.
