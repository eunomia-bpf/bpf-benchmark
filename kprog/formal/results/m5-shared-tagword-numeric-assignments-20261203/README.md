# Shared tag-word numeric clearing assignments

The existing X86CallFrameClearWord module now proves the three original numeric assignments for all six slots. copyWord_step copies the volatile read result. maskWord_step computes word AND NOT (15 shifted by 4 times slot). insertZero_step proves that the original zero-tag insertion keeps the numeric word unchanged. numeric_source checks the exact exported assignments, including their source-specific temporary names.

Proof commit: 0139d876c7887b699512c4221641488087b41c91. Production +0/-0; library proof +76/-0. Three public theorems added to the existing module.

Ten public axiom queries pass without sorryAx or Lean.ofReduceBool. Their closures retain the imported CC.externalFunctionsSem and CC.inlineAssemblySem axioms where reported. Compilation: 2.77 seconds, peak PSS 1,840,765 KiB, CPUs 16-19, one compiler, existing 8 GiB guard. Zero stock-verifier loads and timing runs.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

The retained full-scan and 1,317-query results are referenced in receipt.json. This step adds no full-scan or retained-query rerun result.

Prove source assignments 0/5 reading the shared tag-word pointer at binding offset 64 and assignment 7 reading the selected pointer at binding offset 16 + 8*slot. Compose these with X86CallFrameClearWord load_step/copyWord_step/maskWord_step/insertZero_step/store_step/clearPointer_step through both original nested loops to replace X86CallFrameClear.execute/selected/stable_temps. Then thread the numeric shared word through X86CallFrameComplete, migrate the 41 formal16 retained drafts and run the full dependency scan.

Start from KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean. Layout certificates: results/m5-shared-tagword-clear-boundary-20261203/ClearBoundary.lean. Downstream drafts and scan driver: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json.
