# Stack-base entry shared tag-word migration

Proof commit: 673bc2ee16d7f926a77c35210437dc34313e4fb6.

Two proof modules, +20/-11; runtime production +0/-0. Return-address ownership uses local 18, native-base ownership uses local 9, and name-separation certificates use nineteen locals and seven ghost objects. The full source entry preserves all previous typed observations and now explicitly carries the shared tag-word Mint64 zero read through the real return-zero store and kind1 call entry. Noncomputable sections match the imported AST declarations. No theorem premise or axiom is added.

Two source builds pass; seven fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ProducerStackBaseSource | 28.41 | 4,676,824 |
| X86ProducerStackBasePrefix | 4.55 | 1,876,201 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

Two stack-base entry modules build from current source; seven public theorem axiom queries use these fresh artifacts. Other imports use retained predecessor artifacts. The full dependency scan, including the 353 modules blocked in the earlier scan, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

Start at KProgFormal/ClightRefinement/X86ProducerStackBaseReturn.lean, then X86ProducerStackBaseProvider.lean and X86ProducerEntryReady.lean. Migrate the stale native-base local 14 to local 9, add noncomputable declarations where required by the imported AST, and preserve the new shared-word observation from StackBasePrefix through the provider and final-context proofs. Continue downstream migration before the full dependency scan and 1,317-query suite. Use this receipt run.py with /var/tmp/kprog-tmp/formal49/lean; retained imports link to formal48. Unlink only the target olean symlink before rebuilding each module from source.

No external blocker. The completed step ends here; downstream source migration continues next.
