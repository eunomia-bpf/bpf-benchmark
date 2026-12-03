# Shared tag-word clearing builtin transitions

The library module X86CallFrameClearWord proves the exact original nesting and nine primitive commands for all six slots. Its three Step2 derivations execute the Mint64 volatile read, updated numeric-word store and null-pointer store. Each derivation uses the imported nonvolatile-block rule and retains the memory read or store premise. Source-specific temporary identifiers are checked at every slot.

Seven public theorem axiom queries pass with neither sorryAx nor Lean.ofReduceBool. The three builtin derivations retain the imported CC.externalFunctionsSem and CC.inlineAssemblySem axioms in their printed closures. Compilation used CPUs 16-19, one compiler and the existing 8 GiB guard: 1.56 seconds, peak PSS 1,796,185 KiB.

Proof commit: 6b548e0cb85bd48a7303e0a61a9fcc5a5e76e1cf. Production +0/-0; library proofs +129/-0. Zero stock-verifier loads and timing runs.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568/4661 | 568/4661 |
| BCC | 0/0 | 0/0 |
| Katran | 0/0 | 0/0 |
| OTel | 0/0 | 0/0 |
| Tetragon | 0/0 | 0/0 |
| Tracee | 0/0 | 0/0 |

The named-application inventory is unchanged. The new x86 helper adds one library module and seven public theorems. The predecessor full scan and its 353 blocked modules are retained in receipt.json; this step makes no new full-scan claim.

Use X86CallFrameClearWord source/load_step/store_step/clearPointer_step to migrate X86CallFrameClear.execute: evaluate the six assignments, clear the selected 4-bit tag nibble in one numeric word, compose both loops, and preserve the other nibbles. Then migrate X86CallFrameComplete View/Separated/stage_run and the 41 formal16 downstream drafts before the full dependency scan.
