aframe319: above frame limit; unloaded. Candidate fa0f4c7f92838a87be884a94c82b3a3eeb9542af; cleanup saved and dropped.

Scoped probe scratch preserves result values across 48 width/tag loads; branch-free per-nibble scalar-tag invalidation preserves the prior packed arithmetic semantics on 4,096 adjacent-tag combinations. Four helper provenance fixtures pass. Native source, flags, helper effects and architectural bytes are preserved.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B and rounded chain 512 B. The latter key becomes scalar during the slot-32 reload at P+0xf9c: B29056 reads .bss.kprog_stack+32; B27884 spills that scalar. Packed tag bits are widened before the reload. The candidate changes that bookkeeping expression without a new refusal or safety condition.

New frames [944, 48] B; rounded chain 1024 B; metadata agreement True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1; arm64 275/349 -> 275/349. Other applications keep their receipts.

Exact next step: Compare aframe319 frame allocations with ba172398b5 (480/16 bytes); reduce the measured frame objects while preserving the independent tag arithmetic, then generate and compare. Retain the over-limit B without loading.
