# Producer context and header shared tag-word migration

Proof commit: 88267a6619ac740d0b96e274ef04c60bf1677328.

Two proof modules, +65/-37; runtime production +0/-0. HeaderBound uses nineteen source locals and the existing 79-transition header proof. ContextSetup follows the original RDI array-tag loop for 15 setup transitions and 94 transitions through the header. All readbacks, frames, access and frontier conclusions remain. Source-cut header composition interfaces explicitly require the numeric shared-word read already required by HeaderComplete; the setup stores preserve it by original source-local separation. EntryReady will derive this observation from StackBasePrefix and StackBaseProvider. No axiom is added.

Two source builds pass; ten fresh public theorem axiom queries pass. No sorryAx, Lean.ofReduceBool or new axiom. CPUs 16-19, two threads, 8 GiB guard; no cutoff.

| Module | Seconds | Peak PSS KiB |
| --- | ---: | ---: |
| X86ProducerHeaderBound | 1.29 | 1,781,699 |
| X86ProducerContextSetup | 2.49 | 1,851,197 |

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are source inventory at the named commits. Zero stock-verifier loads and timing runs.

Two modules build from current source and ten fresh axiom queries use their artifacts. Other imports use retained predecessor artifacts. The full dependency scan, including the earlier 353 blocked modules, and the retained 1,317-query suite remain pending. Pointer-valued unsigned-long ADD stays at its imported boundary.

The initial import-overlay failure and the source-loop mismatch are retained in logs and receipt.json.

Start at KProgFormal/ClightRefinement/X86ProducerEntryReady.lean. Its dependencies X86ProducerHeaderBound and X86ProducerContextSetup now source-build. Add a noncomputable section, migrate Fin 24 to Fin 19, native-base local 14 to 9, return local 23 to 18, and Fin 12 ghosts to Fin 7. Bind tagWord in the StackBasePrefix.from_call tuple immediately after ghostReads. Pass the new ContextSetup.to_first_call_with_reads tagWord premise using: intro source; exact <0, (stack.shared_word source).trans (tagWord source)> (Lean tuple notation). Expose the shared-word zero read in Result and preserve it through final context setup using its outside frame and original local separation. Retain the full-entry inputs6/inputs1 premises. Compile EntryReady, then follow downstream imports before the full dependency scan and 1,317-query suite. Use this receipt run.py and /var/tmp/kprog-tmp/formal51/lean, which links retained imports from formal50. Unlink only each target olean symlink before building its source.

No external blocker. This prerequisite migration step is complete.
