aframe320: above frame limit; unloaded. Candidate 2e5443b44e2eb0debebf418e06cbb755e420004c; cleanup saved and dropped.

Invocation-local probe scratch preserves result values across 48 sequential width/tag loads; per-nibble scalar-tag invalidation preserves arithmetic semantics on 4,096 combinations. Four helper provenance fixtures pass. Native source, flags, helper effects and architectural bytes are preserved.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B and rounded chain 512 B. The latter key becomes scalar during the slot-32 reload at P+0xf9c: B29056 reads .bss.kprog_stack+32; B27884 spills that scalar. Packed tag bits are widened before the reload. The candidate changes that bookkeeping expression without a new refusal or safety condition.

New frames [688, 40] B; rounded chain 768 B; metadata agreement True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications keep their receipts.

Exact next step: Read aframe320/frame-object-comparison.json and generated-checks.json; reduce remaining grown capture/spill objects against ba172398b5 (480/16 bytes), preserving native values and the independent tag arithmetic, then generate and compare. Retain the over-limit B without loading.
