aframe314: above frame limit; unloaded. Candidate 3e946a7aa316ed364645a51140faee7b535a9c32; cleanup saved and dropped.

Select the final block entry matching the native source origin. Three entries share the measured debug chain; the final one is the residual store selected by 44205744ae. Preserve native helper provenance, P operations, capture semantics and BTF prototypes. The repeated-origin fixture passes with renamed blocks, shallow debug chains and absent origins.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ed7bcfe68b has frames 696/48 B and rounded chain 768 B; it stayed unloaded. Main allocation/spill delta against 44205744ae: +97/+124 B; helper delta +8/+20 B.

New frames [696, 48] B; rounded chain 768 B; metadata agreement True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1; arm64 274/349 -> 274/349. Other applications keep their receipts.

Exact next step: Measure remaining allocation and spill slots of this candidate, then reduce the measured frame cost before any load.
