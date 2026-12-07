aframe315: one stock-checker verdict recorded: refused. Candidate ba172398b56eb466619a357cbde3b6f01a2ee939; cleanup saved and dropped.

Match surviving native source operations throughout a block after scalar promotion. Direct inspection records one surviving source match behind the first instruction, explaining the absent reshape and retained 128-byte capture. The prefix, renamed-block, repeated-origin, shallow-chain and absent-origin fixture passes. Preserve native semantics, flags and helper prototypes.

Retained verdict: B at 44205744ae refused at B21960 / P+0xcb0 after 5,057 processed, frames 472/16 B and rounded chain 512 B. B at ed7bcfe68b has frames 696/48 B and rounded chain 768 B; it stayed unloaded. Main allocation/spill delta against 44205744ae: +97/+124 B; helper delta +8/+20 B.

New frames [480, 16] B; rounded chain 512 B; metadata agreement True.

comparison.txt: different: rel .relkprobe/trusted sec kprobe/trusted

vlog.txt: /workspaces/kprog-raw/aframe315/results/aframe315-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz	refused	B98937	R2 type=scalar expected=fp, pkt, pkt_meta, map_key, map_value, mem, ringbuf_mem, buf, trusted_ptr_	processed=9229	stack=432+0

refusal-mapping.json: {
  "previous": {
    "commit": "44205744ae",
    "instruction": 21960,
    "native_offset": "0xcb0",
    "processed": 5057
  },
  "earlier": {
    "commit": "7049ffee62",
    "instruction": 144708,
    "native_offset": "0x5d40",
    "processed": 5120
  },
  "processed": 9229,
  "instruction": 98937,
  "section": "kprobe/trusted",
  "section_instruction": 98937,
  "source_location": {
    "offset": 791496,
    "file": "/var/tmp/kprog-tmp/aframe315/build/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r/cache/.build-4b7dac5407e498cb453f702df0dda65ad1e2b226c23f3b5c59da8d12d2c7118f-wztt887c/generated/trusted_arm64.bpf.c",
    "source": "\tARM64_SIM_BPF_CALL_bpf_map_lookup_elem();",
    "line": 27716
  },
  "native_offset": "0x1430"
}

Named application counts before -> after: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1; arm64 275/349 -> 275/349. Other applications keep their receipts.

Exact next step: Read refusal-mapping.json and the indexed log for this candidate; change the next measured native value without changing P, flags, BTF or frame limits. Retain this verdict without a second load.
