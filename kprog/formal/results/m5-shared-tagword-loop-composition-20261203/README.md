# Shared tag-word clearing loop composition

X86CallFrameClearWord.execute_stores composes all nine commands through both original nested loops for every slot. The exact source mask clears the selected four-bit nibble. The pointer read after the shared-word store follows from the initial binding field and memory preservation. The theorem takes the two memory-store witnesses; deriving those witnesses from writable rights is the next step. stable_temps preserves the binding and raw-SP inputs. Volatile builtins compose through CC.Star over the existing Step2 relation.

Proof commit: 011121db37a4db32c6752a8fc995b262cfb84d23. Production +0/-0; library proof +151/-0; two public theorems added.

Nineteen public theorem closure queries pass without sorryAx or Lean.ofReduceBool. Existing imported CC.externalFunctionsSem and CC.inlineAssemblySem remain in the reported closures. Compilation: 3.83 seconds, peak PSS 1,855,968 KiB; CPUs 16-19, one compiler, existing 8 GiB guard. Zero stock-verifier loads and timing runs.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Counts are application-specific source inventory at the named commits; shared helper growth is reported separately. Full-library compilation and the retained 1,317-query suite were not rerun.

Use X86CallFrameClearWord.execute_stores and stable_temps to migrate X86CallFrameClear.execute/selected: construct the two Mint64 store witnesses from writable rights, retain shared-word and null-pointer readbacks plus the outside-target frame, and compose the actual guard. Then thread the numeric shared tag word through X86CallFrameComplete View/Separated/stage_run and its six-stage chain, migrate the 41 formal16 drafts, and run the full dependency scan and closure queries.

Start from KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean. The old clear module has its old byte-tag contract; replacing it is still pending. Volatile builtins require Step2 closure, so the migrated full call-frame proof must use CC.Star rather than InternalRun for those steps.

Downstream drafts and scan drivers: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD stays at its imported boundary. No external blocker.
