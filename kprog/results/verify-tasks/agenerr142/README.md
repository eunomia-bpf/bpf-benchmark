Tracee post-xKDiTz: lossless two-word scalar snapshots

Candidate 9066338d1e59fb869ff1a01cef22434fecd28142: continue 60ba1829a8 inactive representative canonicalization on current master; saved full-width scalars use exact low/high 32-bit accesses. Typed pointer spills keep their full-width representation. The scalar encoding preserves all bits and the original map snapshot. No equality of the four native values is assumed.

Focused checks: 100000 scalar roundtrips, alternate full-width reader, typed representative roundtrips, narrow-cell truncation. BPF compilation emits two 32-bit stores and two 32-bit loads for a scalar snapshot.

Previous B at 60ba1829a8: refused after 16777217 processed instructions, first refusal B19895/P0x2f54, stack 392 B. Earlier capture: B19608/P0x2d44, 769154 visits, 66 incoming states; active fp-32 tag 11, stored P0x2c4/P0x1138, read P0x2dd8. P0x48 loads x20 from args_map. Native source equality and later map immutability are not established.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain with the coordinator census.

State: completed; verdict recorded; candidate saved and worktree removed; candidate status: refused.
Source and verification commit: 9066338d1e59fb869ff1a01cef22434fecd28142.
Comparison: different: rel .relkprobe/trusted sec kprobe/trusted; claim: 1.
Log: /workspaces/kprog-raw/agenerr142/results/agenerr142-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz.

Checker summary: /workspaces/kprog-raw/agenerr142/results/agenerr142-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B19702	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=424

Frame: {
  "section_frame_bytes": {
    ".text": 0,
    "kprobe/trusted": 424
  },
  "method": "Direct R10-relative BPF memory offsets"
}

Services started by this task: generate.pid: 1083272, loadserver.pid: 1083577, pipeline.pid: 1084360; logs and outputs: /workspaces/kprog-raw/agenerr142. Expected pipeline finish by 2026-12-07T04:20:00Z.

NEXT: Read current-instruction-evidence.json and the single-load verdict. Continue only post-xKDiTz with a native-semantics-preserving lowering change for the measured instruction. Restore candidate 9066338d1e in a new task worktree only if its measured representation is useful.
Blockers: none recorded
Recorded: 2026-12-07T04:02:59.290221+00:00
