aframe311: one stock-checker verdict recorded: refused. Candidate 44205744ae4b2f32fb3daba64fb50ca3e4283ab2; cleanup saved and dropped.

The measured residual native store moved from cond.false2900659.i.i to cond.false2891254.i.i after the native source-fact change. Include that block in the existing optional region selector. Source-fact unit checks and Python syntax checks passed. Prior frame diagnosis: main allocation/spill 326/152 B became 367/284 B; helper allocation/spill 0/16 B became 8/44 B. The larger helper retains a 128-byte capture.

Retained verdicts: B at 7049ffee62 refused at B144708 / P+0x5d40 after 5120 processed; B at 65d9090bd8 refused at B1993 / P+0x90 after 1031 processed, frames 480/16 B, rounded chain 512 B.

New frames [472, 16] B; rounded chain 512 B; metadata agreement True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

vlog.txt: /workspaces/kprog-raw/aframe311/results/aframe311-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz	refused	B21960	R1 pointer arithmetic on map_ptr prohibited	processed=5057	stack=384+0

refusal-mapping.json: {
  "previous": {
    "commit": "65d9090bd8",
    "instruction": 1993,
    "native_offset": "0x90",
    "processed": 1031
  },
  "earlier": {
    "commit": "7049ffee62",
    "instruction": 144708,
    "native_offset": "0x5d40",
    "processed": 5120
  },
  "processed": 5057,
  "instruction": 21960,
  "section": "kprobe/trusted",
  "section_instruction": 21960,
  "source_location": {
    "offset": 175680,
    "file": "/var/tmp/kprog-tmp/aframe311/build/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r/cache/.build-3ebf80f94904691ae7b38d13c0123539467f6d8de6f40e9691b07defbd0bbcdd-0rk4droq/generated/trusted_arm64.bpf.c",
    "source": "\tARM64_SIM_BPF_CALL_bpf_map_lookup_elem();",
    "line": 17505
  },
  "native_offset": "0xcb0"
}

Counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.

Exact next step: Use refusal-mapping.json and the indexed log to change the next value at the first refusing instruction; preserve native semantics, flags and frame limits.
