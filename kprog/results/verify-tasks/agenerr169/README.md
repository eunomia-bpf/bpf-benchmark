Tracee post-xKDiTz: generic byte-copy interval and native exit lowering

Read agenerr168 histogram.json and instruction-evidence.json once. The completed collection is at the agenerr168 root; its raw checker log is in diagnostic/. Three busiest iterator heads: B52521/P0x4700 (121 captured visits), B50554/P0x44c8 (121), B46620/P0x3fe0 (115). Their corresponding iterator-destroy sites have 338, 338 and 324 visits. They are generic fallback copies. Full snapshots, with numeric identities normalized, differ at live fp-8, fp-56, fp-72, fp-264, fp-312, fp-328, fp-360, fp-376 and fp-192. Backward BPF register/direct-spill liveness finds no differing live register at these heads. fp-360 carries the native next index (1 or 1..4095); the byte test R9 and iterator fp-232 are overwritten before their next use. loop-head-evidence.json keeps the individual observed intervals and the liveness method.

Production candidate commits (unlanded until the named request gains):
806668c173 Preserve the dominating arm64 address mask at base addition (restores 6fd8a9f7e9 prerequisites).
14c25742bd Materialize the arm64 generic-copy iterator index mask.
e26e213a21 Express the arm64 copy next index at its native bound exit.
79d181488c Compare generic arm64 copy lowering with native loop semantics.

The generic lowering materializes its existing masked iterator index and writes native next=bound at nonzero bound exhaustion. Splitting the existing zero-count comparison before the iterator keeps the initial next and byte when bound is zero. The native zero-byte exit, overlapping writes and NZCV are preserved. This follows design.md's faithful-interpreter requirement and uses the unchanged stock checker.

The map-path draft 58484580f3 was saved and dropped before any generated verdict because source-line evidence placed the measured head in the generic path. Its interrupted generation log is retained. A second generation was interrupted before a verdict to complete the native next-index exit change. Neither interrupted generation claimed or loaded B.

Validation: the generic native versus generated-fragment C comparison passes in ordinary and iterator modes for zero/nonzero bounds through 4095, zero-byte positions and overlapping copies, checking all native counter/next/byte results, memory and flags. The existing native map-copy comparison also passes, including its null-source cases. Only post-xKDiTz is generated.

Current counts: Tracee named 2/3; post-xKDiTz 0/1. No new checker verdict yet. Raw output: /workspaces/kprog-raw/agenerr169/. Source commit for generation: e26e213a21 (test commit changes no lowering).

Completed stage: saved-and-dropped.
New B: e26e213a21c4ba076b395039c3a382f74681d39b; refused; different: rel .relkprobe/trusted sec kprobe/trusted; processed 16777217 insns (limit 16777216) max_states_per_insn 85 total_states 1444590 peak_states 44618 mark_read 0; last checker instruction 53595.
Instruction location: /* 0x4850: ldr x9, [x8] */; 	ARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X9, ARM64_X8, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), 0ULL);.
Static frames: {
  "section_frame_bytes": {
    ".text": 0,
    "kprobe/trusted": 416
  },
  "rounded_chain_bytes": 416,
  "method": "Conservative sum of rounded executable-section frames"
}
Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1.
NEXT: read completion-summary.json and the new B instruction location. Preserve its indexed verdict. If processing-limited, the next step is its one diagnostic capture; if comparison was same, continue from the retained capture without a load. Saved candidate commits are in worktrees-saved.
Blocker: named request remains refused.
