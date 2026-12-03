# Proof migration and retained-library scan

The six initial failing modules compile against the retained current exports. Local environment certificates and direct evaluation derivations split the linked context, MOV header-tail, MOV writer-tail and linked vector-header proofs. Packaged flags use CF/ZF/SF/OF/PF offsets 80/88/96/104/112. ADRP and GOT helper-name exclusion proofs use bounded, kernel-checked local-name segments. The current ALU statement labels and three tag-store loop control transitions propagate through the architectural writer view. Downstream packaged values carry their noncomputable declarations.

The final dependency scan covers 2166 local modules: 7 successful builds, 2 failed modules, 353 blocked dependents and 1804 content-matched modules. The complete library remains open.

1317 public theorem type/axiom queries passed. Their printed closures contain neither sorryAx nor Lean.ofReduceBool. Imported semantic assumptions remain visible in public-queries.log.

The source-name inventory counts tracked ClightRefinement modules and theorem/lemma declarations, including private declarations.

| Application | Before modules/declarations | After modules/declarations |
| --- | ---: | ---: |
| Cilium | 568 / 4586 | 568 / 4647 |
| BCC | 0 / 0 | 0 / 0 |
| Katran | 0 / 0 | 0 / 0 |
| OTel | 0 / 0 | 0 / 0 |
| Tetragon | 0 / 0 | 0 / 0 |
| Tracee | 0 / 0 | 0 / 0 |

The 24 source commits change production by +0/-0 lines and proof/support by +1397/-1040. Every final modified source has a matching successful compiler receipt. The public API audit records the exact statement and step-count migrations.

| Dependency scan | Successful builds | Failed modules | Blocked dependents |
| --- | ---: | ---: | ---: |
| full-library.out | 40 | 4 | 1105 |
| full-library-v2.out | 43 | 5 | 1061 |
| full-library-v3.out | 496 | 7 | 556 |
| full-library-final.out | 19 | 2 | 415 |
| full-library-delivery.out | 0 | 2 | 414 |
| full-library-closeout.out | 0 | 2 | 368 |
| full-library-release.out | 6 | 2 | 361 |
| full-library-current.out | 7 | 2 | 353 |

The final failures are X86CallFrameClear (previous per-value tag-byte contract) and Arm64CiliumCallerConfigBytePrefix (8 GiB memory guard). Next: migrate clearing and frame contracts to the shared tag word, split the ConfigBytePrefix derivation, and repeat the complete scan.

Compiler attempts retain source hashes, source patches, commands, observed heads, outcomes and the 8 GiB memory guard. Proof compilation uses CPUs 16–19 and at most two compiler processes. Raw output stays on persistent storage. The task ran zero stock-verifier loads and zero timing runs.

The retained X86CallFrameClear contract uses per-value tag-byte fields. The current value composite contains only its pointer field. TagWordBoundary.lean checks its size, sole member and absence of the tag field; its closures contain neither sorryAx nor Lean.ofReduceBool. pending-shared-tagword.patch retains 41 interface drafts for the packed-tag clearing, frame and release-contract migration. The pointer-valued unsigned-long ADD case remains at its imported Clight arithmetic boundary. The complete C export and host-oracle binding boundaries retain the predecessor receipt.
