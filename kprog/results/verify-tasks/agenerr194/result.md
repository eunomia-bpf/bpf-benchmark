Tracee post-xKDiTz: exact consumed-capacity byte representation

Production candidate ce148f32982bddb5c75a55a8a38d68a0d3321f4d; generation and verification source are this commit. Restore beccfc5588 on current master. Store 16384 minus the proven W22 value in independent low and high byte cells, reconstruct W22 by subtraction from 16384, and retain its established interval mask. Native reaching definitions and carry guards prove 0 <= W22 <= 16384. Flags, ordered byte accesses, native register values and both exits remain. Fourteen focused semantic and compilation tests pass. Design: I is a faithful 1:1 translation of native semantics without additional checks (kprog/docs/design.md:429).

Capture of beccfc5588: total head visits 1244 / 1230 / 1202 / 1165 / 1033, differences -14 / -28 / -37 / -132. Three heaviest heads: P0x3c8c/B41726 72 visits; P0x3da8/B42671 72; P0x3ec4/B43587 65. fp-352 (native W22) has three forms versus eleven in agenerr191: constant 16384, scalar 0..32767, and scalar 12289..16382. Other values tied at three forms are the buffer pointer, iterator index, saved scalar and byte temporary. Native-value-comparison.json preserves both captures. Predecessor server 1997786 and collector 1997947 have exited. No duplicate diagnostic was run.

Current status: refused. Rounded call chain: 448 B. Pipeline: {"returncode": 0, "state": "worktree-drop", "time": 1796677524.2241876}.
/workspaces/kprog-raw/agenerr194/results/agenerr194-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B45576	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392+0

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Other applications retain their recorded counts; none generated or loaded.

NEXT: Read instruction-evidence.json and the retained refusal; for a processing-limit refusal take the one permitted diagnostic of this new B and map the next measured native value. Do not repeat its ordinary load.
Background PIDs: {}. Expected output: /workspaces/kprog-raw/agenerr194/generate.done, static-frame.json, records.json, agenerr194-000-result.tar.gz, collection.done, instruction-evidence.json. Generation normally finishes within 15 minutes from launch, relay load within 5 minutes of dispatch. The task worktree is removed by the pipeline after its verdict; its TTL is three hours.
Blockers: named request remains without an acceptance.
