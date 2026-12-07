Tracee post-xKDiTz: exact byte materialization of native remaining capacity

Production candidate beccfc5588f0fe2fc940d3870c3aa157e8d7c82d; generation and verification source are this commit. Restore 281fa1f8f4 on current master, split the proven W22 value into independent low and high byte cells, reconstruct the exact word, and retain its established interval mask. Native reaching definitions and carry guards prove 0 <= W22 <= 16384. Flags, ordered byte accesses, native register values and both exits remain. Fourteen focused semantic and compilation tests pass. Design: I is a faithful 1:1 translation of native semantics without additional checks (kprog/docs/design.md:429).

Capture of 281fa1f8f4: total head visits 1244 / 1230 / 1202 / 1165, differences -14 / -28 / -37. Three heaviest heads: P0x3ec4/B43465 148 visits; P0x40fc/B45336 148; P0x3fe0/B44405 141. Each has eleven fp-352 forms (native W22), seven fp-64 pointer forms and three iterator-index forms. Within a single reference, the byte temporary has three forms and the iterator has two. Native-value-comparison.json retains every differing value next to the agenerr190 evidence. Predecessor server 1976941 and collector 1977149 have exited; no duplicate diagnostic was run.

Current status: refused. Rounded call chain: 448 B. Pipeline: {"returncode": 0, "state": "worktree-drop", "time": 1796675804.0756295}.
/workspaces/kprog-raw/agenerr192/results/agenerr192-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B41166	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none generated or loaded.

NEXT: Read instruction-evidence.json and the retained refusal; for a processing-limit refusal take the one permitted diagnostic of this new B and map the next measured native value. Do not repeat its ordinary load.
Background PIDs: {}. Expected output: /workspaces/kprog-raw/agenerr192/generate.done, static-frame.json, records.json, agenerr192-000-result.tar.gz, collection.done, instruction-evidence.json. Generation normally finishes within 15 minutes from launch, relay load within 5 minutes of dispatch. The task worktree is removed by the pipeline after its verdict; its TTL is three hours.
Blockers: named request remains without an acceptance.
