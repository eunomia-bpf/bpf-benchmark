Tracee post-xKDiTz: bounded copy successor and separate native exits

Candidate 9674a6d70a380a33d7fcba27d1588723a920f3e0 restores 59b868bcba on current master and retains the landed immutable-table lowering. The bounded native copy successor is represented by one unsigned word. Byte-zero and bound exits are emitted separately. The bound is at most 4095, so the successor has exactly the native 64-bit value. Native values, access order, flags and exit precedence are preserved. Fourteen focused native semantic tests pass. Design sentence: I is a faithful 1:1 translation of native semantics without additional checks.

The completed 59b868bcba capture ranks B41174/P0x3c8c (68 call records), B42094/P0x3da8 (64), B43013/P0x3ec4 (58). Their copy-index and byte intervals differ between visits. narrowing-evidence.json retains the exact values and comparison with agenerr180, beside the retained agenerr181/narrowing-evidence.json summary (agenerr180/narrowing-evidence.json does not exist). Predecessor collector finished and server 1849479 had exited.

Pipeline state: complete; request status: refused. Rounded call chain: 448 bytes. Comparison, claim and verdict are recorded in records.json. Verification source commit: 9674a6d70a380a33d7fcba27d1588723a920f3e0.

/workspaces/kprog-raw/agenerr183/results/agenerr183-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B43295	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications keep their recorded counts; none generated or loaded.
Production status: saved and dropped when complete; worktree status in pipeline-state.json.
NEXT: Read instruction-evidence.json and the first refusal. For a processing-limit verdict obtain this changed B single permitted state diagnostic, compare its three heaviest heads with agenerr182, then change the measured native value representation; do not repeat its ordinary load.
Background PIDs: {"generate": "1859761", "loadserver": "1859760", "pipeline": "1860554"}. Expected outputs: generate.done, static-frame.json, records.json, agenerr183-000-result.tar.gz, collection.done under /workspaces/kprog-raw/agenerr183. Expected generation and relay load completion within 15 minutes of dispatch; no repeated load.
Blockers: none.
