# Shared tag-word pointer-reading assignments

The existing X86CallFrameClearWord module proves source assignments 0, 5 and 7 for all six slots. The first two read the shared tag-word pointer at binding byte 64; the last reads the selected pointer at byte 16 + 8*slot. pointer_source checks the exact exported statements and their temporary names. The field layout certificates are now library theorems.

Proof commit: d3fa38a701ab57527d2f62878a6a7c577e0a65e2. Production +0/-0; library proof +144/-0. Seven public theorems added, including the three assignment transitions.

Seventeen public theorem axiom queries pass without sorryAx or Lean.ofReduceBool. Closures retain CC.externalFunctionsSem and CC.inlineAssemblySem where reported. Compilation: 3.06 seconds, peak PSS 1,872,830 KiB; CPUs 16-19, one compiler, existing 8 GiB guard. Zero stock-verifier loads and timing runs.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

Application-specific module/theorem counts are unchanged; these are shared X86 helper proofs. The retained full scan and 1,317-query results are referenced in receipt.json. Neither scan was rerun during this step.

Compose the nine primitive commands using X86CallFrameClearWord.source through both original nested loops. Use readWordPointer_step/load_step/copyWord_step/maskWord_step/insertZero_step/writeWordPointer_step/store_step/readPointer_step/clearPointer_step to replace X86CallFrameClear.execute/selected/stable_temps. Thread the numeric shared word through X86CallFrameComplete, migrate the 41 formal16 drafts and run the full dependency scan.

Start from KProgFormal/ClightRefinement/X86CallFrameClearWord.lean, X86CallFrameClear.lean and X86CallFrameComplete.lean. Commands 0/5/7 now have assignment theorems; commands 2/3/4 have the numeric assignment theorems, and commands 1/6/8 have volatile builtin Step2 theorems. Loop composition must use the Step2 relation for volatile builtins. The source theorem preserves both original loop nests. Pointer-read memory premises for the later assignments must be preserved across the shared word store.

Downstream drafts and scan driver: /workspaces/.agent-state/kprog-lanes/coordinator/cx/formal16/pending-shared-tagword.patch, library-readonly.py, topo-guarded-initial.py and direct-cache.json. Pointer-valued unsigned-long ADD stays at its imported boundary.
