Tracee post-xKDiTz: bounded copy successor and separate native exits

Candidate 9674a6d70a380a33d7fcba27d1588723a920f3e0 restores 59b868bcba on current master and retains the landed immutable-table lowering. The bounded native copy successor is represented by one unsigned word. Byte-zero and bound exits are emitted separately. The bound is at most 4095, so the successor has exactly the native 64-bit value. Native values, access order, flags and exit precedence are preserved. Fourteen focused native semantic tests pass. Design sentence: I is a faithful 1:1 translation of native semantics without additional checks.

The completed 59b868bcba capture ranks B41174/P0x3c8c (68 call records), B42094/P0x3da8 (64), B43013/P0x3ec4 (58). Their copy-index and byte intervals differ between visits. narrowing-evidence.json retains the exact values and comparison with agenerr180, beside the retained agenerr181/narrowing-evidence.json summary (agenerr180/narrowing-evidence.json does not exist). Predecessor collector finished and server 1849479 had exited.

Pipeline state: generation-running; request status: generation-running. Rounded call chain: pending bytes. Comparison, claim and verdict are recorded in records.json. Verification source commit: 9674a6d70a380a33d7fcba27d1588723a920f3e0.


Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications keep their recorded counts; none generated or loaded.
Production status: saved and dropped when complete; worktree status in pipeline-state.json.
NEXT: Read pipeline-state.json and finish only the missing generation, bsame comparison, claim, first load or result collection; keep existing claims and verdicts. Background pipeline performs these steps and records the outcome.
Background PIDs: {"generate": "1859761", "loadserver": "1859760", "pipeline": "1860554"}. Expected outputs: generate.done, static-frame.json, records.json, agenerr183-000-result.tar.gz, collection.done under /workspaces/kprog-raw/agenerr183. Expected generation and relay load completion within 15 minutes of dispatch; no repeated load.
Blockers: none.
