Tracee runtime-destination scalar tag-range lowering

The agenerr136 pipeline completed with a same-B comparison against agenerr135. Its retained refusal remains B32029/P0x2e3c, 16,777,217 processed instructions, frame 392 B. No claim or load was repeated. The current-instruction-evidence.json and B-mapping.json.gz files named by the preceding receipt were absent; the first refusal was mapped using agenerr135 retained B-mapping.json.gz.

Candidate 70bc11267ac6f3bf32a7d470d88d87330f837184 restores prerequisites b95b859b39, d3b66d4f56, 50473b8667 and 2264282c05. The previous scalar range lowering required a compile-time destination and generated the same B. The new lowering enumerates constant logical tag slots for runtime in-bounds destinations and lengths. It preserves native byte writes, helper calls, all tags outside the range, and the original paths for copies and out-of-capacity ranges. Host checks passed 98,945 runtime destination/length pairs and 8,192 packed-tag executions over 512 capacities.

Counts before -> after: Tracee named 2/3 -> 2/3; post-xKDiTz 0/1 -> 0/1. Application totals come from the coordinator census. Generation and verification source: 70bc11267ac6f3bf32a7d470d88d87330f837184.

Candidate saved and worktree removed.
Request arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz: refused; comparison same bea6331d150ade44e17b353ece5611248dd97fe879015e639f2a97bbc4eb7070; claim None; log /workspaces/kprog-raw/agenerr135/results/agenerr135-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz.

candidate-vlog.txt: /workspaces/kprog-raw/agenerr135/results/agenerr135-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz	refused	B32029	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=392

static-frame.json: {
  "section_frame_bytes": {
    ".text": 0,
    "kprobe/trusted": 392
  },
  "method": "Direct R10-relative BPF memory offsets"
}

visit-summary.json: [
  {
    "request": "arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz",
    "source_commit": "70bc11267ac6f3bf32a7d470d88d87330f837184",
    "log": "/workspaces/kprog-raw/agenerr135/results/agenerr135-000/arm64_qemu_corpus_19700101_000002_713901-post-xKDiTz.log.gz",
    "mode": "retained-same",
    "instruction_records": 3143,
    "most_frequent": [
      {
        "B": 0,
        "visits": 2
      },
      {
        "B": 1,
        "visits": 1
      },
      {
        "B": 3,
        "visits": 1
      },
      {
        "B": 4,
        "visits": 1
      },
      {
        "B": 5,
        "visits": 1
      },
      {
        "B": 6,
        "visits": 1
      },
      {
        "B": 7,
        "visits": 1
      },
      {
        "B": 8,
        "visits": 1
      }
    ],
    "method": "Count available instruction records from this load log; a bounded log retains only its available records."
  }
]

Recorded 2026-12-07T02:56:11.369327+00:00. Workspace address 10.42.1.20. PIDs {"generate": "970813", "loadserver": "973763", "pipeline": "973764"}. Only generation has the 6 GiB limit; the guest has 16 GiB.
Expected outputs: /workspaces/kprog-raw/agenerr137/generate.done, records.json, static-frame.json, agenerr137-000-result.tar.gz, pipeline.done or pipeline.error. Remote directory /home/yunwei37/kprog-verify/agenerr137.
Pipeline deadline 2026-12-07T03:18:45.888320+00:00. Worktree expires three hours after creation.

NEXT: Read current-instruction-evidence.json, B-mapping.json.gz and visit-summary.json. Select the next faithful lowering for the measured live interval; restore candidate 70bc11267ac6f3bf32a7d470d88d87330f837184 in a fresh task worktree when needed.
Blockers: none.
