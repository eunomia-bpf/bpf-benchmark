aframe308: one stock-checker verdict recorded: refused.

Candidate 65d9090bd82d53a54b309e63635ace0fdd94645e integrates the retained 2f3cfc4d07 lowering and selects cond.false2900659.i.i, the residual boundary corresponding to cond.false2900144.i.i at 7049ffee62. The three-level source origin is [108511, 70516, 32498]; all 87 normalized instruction shapes agree. Debug/source-location identifiers and SSA names are normalized for this comparison.

Per-slot comparison against 7049ffee62: entry allocation/spill/padding 326/152/2 B -> 367/288/9 B, entry frame 480 -> 664 B; helper allocation/spill/padding 0/16/0 B -> 8/44/4 B, helper frame 16 -> 56 B. The later B has a 128-byte capture at -344 and a 736-byte rounded chain. frame-slots-vs-7049.json records every allocation and spill slot. B at 7049ffee62 remains refused at B144708 / P+0x5d40 after 5120 processed instructions. B at 2f3cfc4d07 remains unloaded.

Fresh frames: [480, 16] B; rounded chain 512 B. LLVM/BTF metadata agreement: True.

comparison.txt: different: btf rel .rel.text rel .relkprobe/trusted sec .text sec kprobe/trusted

vlog.txt: /workspaces/kprog-raw/aframe308/results/aframe308-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz	refused	B1993	math between map_value pointer and register with unbounded min value is not allowed	processed=1031	stack=376+0

First refusal mapping: {"previous": {"commit": "7049ffee62", "instruction": 144708, "native_offset": "0x5d40", "processed": 5120}, "processed": 1031, "instruction": 1993, "section": "kprobe/trusted", "section_instruction": 1993, "source_location": {"offset": 15944, "file": "/var/tmp/kprog-tmp/aframe308/build/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r/cache/.build-0d91d6aa18e66ad2e97723c2de196170ca010b796e12d457e2481eb2261a34b9-d78dr3qb/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_STORE, ARM64_SP, ARM64_X8, ARM64_REG_NONE, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), 72ULL);", "line": 924}, "native_offset": "0x90"}

Counts before -> after: BCC 23/23 -> 23/23; Cilium 28/28 -> 28/28; Katran 1/1 -> 1/1; OTel 6/13 -> 6/13; Tetragon 66/115 -> 66/115; Tracee 140/169 -> 140/169; arm64 264/349 -> 264/349; post-HZ4h1r 0/1 -> 0/1.

Cleanup: saved and dropped. Exact next step: Use refusal-mapping.json and the indexed log to change the next value at the first refusing instruction while preserving native semantics and BTF. Keep this verdict beside B144708 / P+0x5d40 / 5120.
