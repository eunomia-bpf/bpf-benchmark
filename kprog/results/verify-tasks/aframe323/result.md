aframe323: above frame limit; unloaded. Candidate cb7c51db8820b47d2afb341dc367ea75f134833b; cleanup saved and dropped.

Standard LLVM Instruction Combining follows final capture scalar promotion, allowing ten fixed-point iterations. The saved-IR experiment measures 544 bytes versus the predecessor 552 bytes. The mutable-capture fixture compares native outputs and helper effects on 32 inputs. Native source, flags, helper effects and architectural bytes are preserved.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ba172398b5 refused at B98937 / P+0x1430 after 9,229 processed, frames 480/16 B and rounded chain 512 B. The latter key becomes scalar during the slot-32 reload at P+0xf9c: B29056 reads .bss.kprog_stack+32; B27884 spills that scalar. Packed tag bits are widened before the reload. The candidate changes that bookkeeping expression without a new refusal or safety condition.

Spill evidence: {
  "baseline_commit": "ba172398b5",
  "candidate_commit": "cb7c51db88",
  "baseline_entry_spill_bytes": 152,
  "baseline_helper_spill_bytes": 16,
  "predecessor_spill_bytes": 300,
  "combined_spill_bytes": 304,
  "first_refusal_retained": {
    "B": 98937,
    "P": "0x1430",
    "processed": 9229
  },
  "next": "Inspect the long live ranges at native P+0xcdc and P+0x18a8; first shorten the post-inlining ranges that add spill objects. Each spill slot retains all measured store/load origins in spill-origins.json."
}

New frames [544] B; rounded chain 544 B; metadata agreement no capture helper.

comparison.txt: different: rel .relkprobe/trusted sec kprobe/trusted

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications keep their receipts.

Exact next step: Read aframe323/frame-object-comparison.json and generated-checks.json; read frame-object-comparison.json and final native-spill objects; reduce the remaining single-frame excess against ba172398b5 (480/16 bytes). The saved-IR candidate removes capture.compact but measures 544 bytes. Read spill-origins.json: the saved-IR cleanup has 38 spill objects (304 B), including frequently accessed slots at -248/-272/-448 mapped to P+0xcdc and P+0x18a8. Shorten the post-inlining live ranges at those operations, preserving native values; then generate, measure, compare and load a changed in-limit B once. Retain the over-limit B without loading.
