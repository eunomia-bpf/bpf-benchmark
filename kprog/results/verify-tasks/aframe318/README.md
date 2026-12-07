aframe318: above frame limit; unloaded. Candidate 8d3ac69962a45de02d5f0659633d777e12d583fa; cleanup saved and dropped.

Branch-free per-nibble scalar-tag invalidation preserves the prior packed arithmetic semantics on 4,096 adjacent-tag combinations. Four helper provenance fixtures pass. Native source, flags, helper effects and architectural bytes are preserved.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B and rounded chain 512 B. The latter key becomes scalar during the slot-32 reload at P+0xf9c: B29056 reads .bss.kprog_stack+32; B27884 spills that scalar. Packed tag bits are widened before the reload. The candidate changes that bookkeeping expression without a new refusal or safety condition.

Isolated tag update: {
  "conditional": {
    "conditional_jumps": 48,
    "stack_accesses": 74,
    "instruction_lines": 298
  },
  "arithmetic": {
    "conditional_jumps": 0,
    "stack_accesses": 44,
    "instruction_lines": 284
  }
}

New frames [952, 48] B; rounded chain 1024 B; metadata agreement True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1; arm64 275/349 -> 275/349. Other applications keep their receipts.

Exact next step: Compare aframe318 frame allocations with ba172398b5 (480/16 bytes); reduce the measured frame objects while preserving the independent tag arithmetic, then generate and compare. Retain the over-limit B without loading.
