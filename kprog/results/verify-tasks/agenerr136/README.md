Tracee fixed-destination scalar tag-range lowering

Previous pipeline.done was read once. B at 50473b8667 remains refused: B32029/P0x2e3c, 16,777,217 processed instructions, frame 392 B. The recorded load was not repeated.

Retained instruction evidence at e1b2dbe61b records the P0x3540 tag loop at B32862 with 39,221 exclusive visits, 361 head visits and varying incoming scalar intervals 9..15, 9..23 and 9..31. This motivates removing the tag-loop index for scalar writes with fixed destinations and runtime in-bounds lengths. Copy ranges and other scalar ranges keep the original lowering. Native byte writes, helper calls and logical tags outside the written range keep their semantics.

Candidate 2264282c0584a1277bce3adc7d006db2e6727d85 includes prerequisites b95b859b39, d3b66d4f56 and 50473b8667. Host checks passed 98,945 runtime-length ranges, including empty, unaligned and original-path out-of-capacity ranges, and 8,192 packed-tag executions over 512 capacities. Generation and verification source: 2264282c0584a1277bce3adc7d006db2e6727d85.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals remain with the coordinator census.

Candidate verdict recorded; worktree saved and removed.
Request arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz: refused; comparison same bea6331d150ade44e17b353ece5611248dd97fe879015e639f2a97bbc4eb7070; claim None; log /workspaces/kprog-raw/agenerr135/results/agenerr135-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz.

Checker summary:
/workspaces/kprog-raw/agenerr135/results/agenerr135-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B32029	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392

Static frame evidence: {
  "section_frame_bytes": {
    ".text": 0,
    "kprobe/trusted": 392
  },
  "method": "Direct R10-relative BPF memory offsets"
}

Recorded 2026-12-07T02:48:54.385695+00:00. Workspace address: 10.42.1.20. PIDs: {"generate": "961489", "loadserver": "961490", "pipeline": "963483"}. The guest has 16 GiB; only generation is limited to 6 GiB.
Expected output: /workspaces/kprog-raw/agenerr136/generate.done, records.json, static-frame.json, agenerr136-000-result.tar.gz and pipeline.done or pipeline.error. Remote directory: /home/yunwei37/kprog-verify/agenerr136.
Pipeline deadline: 2026-12-07T03:11:13.886987+00:00. Relay availability is external. Worktree TTL ends approximately 2026-12-07T05:38Z.

NEXT: Read current-instruction-evidence.json and B-mapping.json.gz, then select the next faithful lowering. Restore saved candidate 2264282c0584a1277bce3adc7d006db2e6727d85 in a fresh task worktree when needed.
Blockers: none.
