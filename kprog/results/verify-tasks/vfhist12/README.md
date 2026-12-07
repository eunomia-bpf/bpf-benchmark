vfhist12: frame-padding result and first interval refusal mapped.

Candidate 96dc97bca44677eab96dc2b4bfffdbea2ec9e1ba — Place disjoint helper cells in packed frame tail padding. Unlanded; saved and dropped.
This session changes receipts only: zero production lines, zero generations, zero claims and zero loads.

The completed vfhist11 jobs produced main/helper frames of 512/16 bytes. The preceding measurement was 520/16 bytes. Tail padding now contains the one-byte cell at aggregate offset 500. Direct-web extent is 501 bytes, allocated in 504 bytes; direct-web live peak remains 488 bytes. The task's preceding whole-frame live peak was 505 bytes. The remaining eight-byte helper cell fits in the 512-byte main frame. These are layout measurements, separate from acceptance.

B at 96dc97bca44677eab96dc2b4bfffdbea2ec9e1ba is refused at B7773, processed 586, reported stack 512+0. The completed driver compared it with B at a576f90f5cf2d44d6b719f298979a72aa352a016 and found different executable relocation material. Its claim exit 1 reserved the first load; one load ran and add exit 0 recorded refusal. The read-only lookup in this session returned the retained refusal (exit 0). The existing checker log was summarized in this session. No request was regenerated or reloaded.

B7773 is r0 += r1. The checker identifies r0 as a config_map value pointer (key 4 bytes, value 272 bytes), and r1 as scalar id 32 reloaded from fp-432 with no finite lower bound. The immediate preceding branch tests w2 == 4; the recorded state still gives r1 no finite lower bound. This is the first observed interval/type refusal of this B.

Debug information maps B7773 to generated source line 4853, the lowering of P PC 0x1432, add rax,0x10. The native proof object independently records the same instruction at 0x1432, preceded by mov rax,r13 at 0x142f. instruction-source.json preserves the source and checker excerpts; instruction-disassembly.txt and native-instruction.txt preserve the corresponding B and P instructions. The native proof object is the source of these PCs.

Counts before -> after, using retained historical application counts from vfhist11; no census run:
- Named Tracee post-x5cCW4: 0/1 -> 0/1.
- Tracee: 75/95 -> 75/95.
- Tetragon: 18/38 -> 18/38.
- OTel: 6/6 -> 6/6.
- Total: 99/139 -> 99/139.
Earlier verdicts stay with their respective B and generation commits. The candidate's refusal adds its own recorded verdict.

Candidate worktree vfhist11 was saved to /workspaces/kprog-raw/worktrees-saved/kprog-vfhist11-20261207T032837Z and removed. Commit 96dc97bca44677eab96dc2b4bfffdbea2ec9e1ba remains in the object store. All raw logs and indexed verdicts remain under /workspaces. Compiler intermediates under /var/tmp/kprog-tmp/vfhist11 are removed after evidence extraction. No new task worktree is needed for this receipt-only continuation.

Raw evidence: /workspaces/kprog-raw/vfhist12/; prior completed driver and checker log: /workspaces/kprog-raw/vfhist11/candidate-completion.json and guest-001/x86_kvm_corpus_20261201_143829_608812-post-x5cCW4.log.gz. Generation and verification source commit: 96dc97bca44677eab96dc2b4bfffdbea2ec9e1ba.

Exact next step: restore the saved candidate into a fresh bounded task worktree and trace preservation of the config_map offset interval across P mov rax,r13 (0x142f) and add rax,0x10 (0x1432), including the scalar reload from fp-432. Preserve source semantics and observable operations, and retain refusal for a genuine source-semantic failure. After a justified compiler change, generate only post-x5cCW4, compare against the retained B at 96dc97bca4, and use the claim protocol to load a changed B once. Land only on a named-request gain. The measured frame problem is resolved; the remaining observed blocker is the interval/type refusal above.

No background jobs remain from this step. PIDs 1009352 and 1009353 have exited.
