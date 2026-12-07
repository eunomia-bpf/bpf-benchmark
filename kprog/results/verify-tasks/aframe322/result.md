aframe322: above frame limit; unloaded. Candidate da2589bfe632263328b3c7f99631ba562d1404c7; cleanup saved and dropped.

Recovered invocation-local scratch lowering preserves concurrent changes. LLVM inlines the final private capture consumer and promotes its fields. The saved-IR experiment removes the 136-byte capture and measures one 544-byte frame, down from the predecessor rounded chain of 768 bytes. Mutable capture and helper effects agree on 32 inputs; constant capture fixtures agree on 64 inputs; 48 sequential probe results agree. Native source, flags, helper effects and architectural bytes are preserved.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B and rounded chain 512 B. The latter key becomes scalar during the slot-32 reload at P+0xf9c: B29056 reads .bss.kprog_stack+32; B27884 spills that scalar. Packed tag bits are widened before the reload. The candidate changes that bookkeeping expression without a new refusal or safety condition.

New frames [552] B; rounded chain 576 B; metadata agreement no capture helper.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications keep their receipts.

Exact next step: Read aframe322/frame-object-comparison.json and generated-checks.json; read frame-object-comparison.json and final native-spill objects; reduce the remaining single-frame excess against ba172398b5 (480/16 bytes). The saved-IR candidate removes capture.compact but measures 544 bytes. Next test ordinary LLVM instcombine after final capture promotion, preserving native values, then generate and compare. Retain the over-limit B without loading.
