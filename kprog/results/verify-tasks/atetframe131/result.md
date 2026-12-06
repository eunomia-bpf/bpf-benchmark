Source candidates: 96f8dfb485 Restore compact arm64 provenance lowering on current source; 3278997d3f Carry ordinary array pointer facts through arm64 save and restore.
Restored focused tests: 42 passed. Ordinary-array provenance tests: 11 passed.
Native source analysis at P0x558: x19 is nonnull filter_map origin P0x58, value size 4096, offset 0..1023, preserved through the callee save and restore. The earlier per-CPU-only analysis had no x19 fact there. The candidate uses the existing architectural value/tag cells and ordinary use-site emission.
Action: drop completed. Verdict: refused.
/workspaces/kprog-raw/atetframe131/results/atetframe131-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B316	invalid write to stack R10 off=-632 size=8	processed=575	stack=232
Frame evidence: {"retained-472": {".text": 0, "kprobe/trusted": -472}, "restored": {".text": 0, "kprobe/trusted": -672}, "candidate": {".text": 0, "kprobe/trusted": -672}}
Landed counts: Tetragon post-BZEDvA 0/1 -> 0/1. BCC/Cilium/Katran/OTel/Tracee: zero named requests each. Conditional fifteen unchanged.
Exact next step: Inspect frames.json and the indexed first refusal. Use captured MIR when present to split the x19 payload/tag reaching-value lifetimes or rematerialize the address at its use, then generate only post-BZEDvA and claim a changed B once.
Raw evidence: /workspaces/kprog-raw/atetframe131/. No generation or guest job remains for this task.
