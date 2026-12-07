aframe313: above frame limit; unloaded. Candidate ed7bcfe68b3c43f4c98cc7b42cb8eff7d1b004f1; cleanup saved and dropped.

Retain source-origin region selection and native helper provenance from c13c0c6ac0. Compact the final private capture only for fields with one dominating constant initialization and no later write. Four fixtures and 64 input outputs agree, including mutable outputs, partial stores, multiple writes and escaped addresses. On prior final IR two immutable fields are removed; capture alignment leaves its allocation at 128 bytes.

Retained verdicts: B at 7049ffee62 refused at B144708 / P+0x5d40 after 5120 processed; B at 65d9090bd8 refused at B1993 / P+0x90 after 1031 processed, frames 480/16 B, rounded chain 512 B.

New frames [696, 48] B; rounded chain 768 B; metadata agreement True.

comparison.txt: different: rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications keep their receipts.

Exact next step: Measure remaining allocation and spill slots of this candidate, then reduce the measured frame cost before any load.
