# Tracee context provenance at the helper call

Named request: x86 Tracee post-3EJcuD. Candidate 993440e11f was generated and loaded by the preceding session. This continuation inspected that retained result and completed the measured-cause step. Production changes landed: 0. This continuation generated 0 B and performed 0 loads.

| Application and named scope | Before accepted/total | After accepted/total |
| --- | --- | --- |
| x86 Tracee post-3EJcuD | 0/1 | 0/1 |

The preceding session generated one changed B, compared it against cptracee11 with bsame.py, received different, reserved its index key, loaded it once, and indexed refused. The retained B at 993440e11f is refused at B147401: R1 type=scalar expected=ctx. It processed 1,403,168 instructions and reported stack depth 512+16 B. Its B digest is ac40329aecd8a91d48683e4052a986e904b4edf3bcc6c56a923dc72b51e77ebd. The load used verification source e4b78e9953b04eacd41e9fa0319ad04a9a8e27d6 and ran 2026-12-05T18:53:45Z through 18:53:53Z. These are the preceding session's recorded measurements.

The entry context remains typed in a private B frame cell: B144 stores ctx to fp-320 and B147285 reloads it as ctx. The actual argument's scalar value has another origin. B146765-B146769 form the address of __x86_sim_stack_arena at offset 160 (216-56); B146772 loads scalar from that address. B146791 saves it to fp-312 and B147286 reloads scalar. B147386 copies ctx to R1, B147387 compares the candidate with ctx, and the recorded path executes B147388, copying the scalar candidate to R1 before helper 25 at B147401. This path establishes a simulated-stack type-preservation problem beyond the narrowed dead-byte normalization.

The arena load maps to generated C line 19474, native P 0x441e: a 64-bit load from RSP+160 into R12. The generated source also has stores to RSP+160 from RBX at P 0x465 and P 0x702, and a load into RDI at P 0xdb1. These are syntactic accesses; establishing their reaching definitions and aliases remains the next proof obligation. This receipt does not classify P as semantically invalid.

The two frame candidates were 656+16 and 512+16 B; the latter was selected. Rounding each frame to 32 B gives a 544 B chain. With a 16 B helper, the entry must be at most 480 B to fit the 512 B chain limit.

The candidate is saved at:
/workspaces/kprog-raw/worktrees-saved/kprog-cptracee12-20261205T191051Z

The saved candidate changes kprog/verifier_shaping.py by +594/-6 lines and adds three freeze-ledger lines relative to its parent (+597/-6 total). This continuation made no production edit. It preserved the earlier candidate as an unlanded checkpoint because the named request gained no acceptance.

Evidence: evidence.json and /workspaces/kprog-raw/cptracee12/cptracee13-{register-flow,spill-flow,arena160-operations,frame-choice}.json, cptracee13-source-load.txt, the existing request-context.json, bsame.txt, claim.log, add.log, and load-x86/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD.log.gz. The original refusal stays indexed.
