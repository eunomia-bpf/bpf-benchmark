Tracee post-xKDiTz: native remaining-capacity normalization

Production candidate 281fa1f8f487a4c6b657a365f06febad5b544228: restore 4c801024f7 on current master and store/reload proven W22 remaining capacity through an exact volatile halfword before the existing AND 32767. Native carry guards and reaching definitions prove 0 <= W22 <= 16384. Native registers, flags, ordered byte accesses and both exits remain. Fourteen focused semantic and compilation tests pass. Design: I is a faithful 1:1 translation of native semantics without additional checks (kprog/docs/design.md:429).

Prior 4c801024f7 capture: P0x3c8c/B41550 has 101 visits, P0x3da8/B42488 has 98, P0x3b70/B40599 has 85. At the heaviest head fp-352 (W22) has five forms and fp-64 has four. Full head visits over three captures: agenerr186 1244, agenerr187 1230, agenerr189 1202, falling by 14 then 28. These count iterator-next instruction records in the retained rotating captures. Every head is recorded in head-totals.json. agenerr188/native-value-comparison.json uses agenerr187, while agenerr186 is its preceding capture. Predecessor server 1948205 and collector 1948208 have exited.

Current status: refused. Rounded call chain: 448 B. Pipeline: {"returncode": 0, "state": "worktree-drop", "time": 1796674237.1161287}.
/workspaces/kprog-raw/agenerr190/results/agenerr190-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B41275	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none generated or loaded.

NEXT: Read this candidate instruction-evidence.json and retained refusal. If it reached the processing limit, take its one permitted diagnostic, map the heaviest head and the native remaining-capacity value, then choose the next semantics-preserving lowering change in a fresh task worktree. Do not repeat the ordinary load.
Background PIDs: {}. Expected outputs: /workspaces/kprog-raw/agenerr190/generate.done, static-frame.json, records.json, agenerr190-000-result.tar.gz, collection.done, instruction-evidence.json. Generation usually completes within 15 minutes; relay load within 5 minutes of dispatch.
Blockers: named request remains without an acceptance.
