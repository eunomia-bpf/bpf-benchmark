aframe317: above frame limit; unloaded. Candidate 30c834c27816b3b5c182dde2153d78733fdfe781; cleanup saved and dropped.

Per-nibble scalar-tag invalidation preserves the prior packed arithmetic semantics on 4,096 adjacent-tag combinations. Four helper provenance fixtures pass. Native source, flags, helper effects and architectural bytes are preserved.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B and rounded chain 512 B. The latter key becomes scalar during the slot-32 reload at P+0xf9c: B29056 reads .bss.kprog_stack+32; B27884 spills that scalar. Packed tag bits are widened before the reload. The candidate changes that bookkeeping expression without a new refusal or safety condition.

New frames [952, 48] B; rounded chain 1024 B; metadata agreement True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1; arm64 275/349 -> 275/349. Other applications keep their receipts.

Exact next step: Compare frame allocations with ba172398b5 (480/16 bytes), reduce newly introduced frame objects while keeping the independent tag expression, then generate and compare; keep this over-limit B unloaded.
