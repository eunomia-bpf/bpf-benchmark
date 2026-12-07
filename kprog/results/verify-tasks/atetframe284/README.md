atetframe284: fixed cell selection for packed stack-tag reads.

Production candidates (saved dependencies until landing):
2fc18b9006426c965c5c291397448bdf71f40bca — Retain grouped release source for packed tag read measurement (15 predecessor source/test paths and current opening evidence).
912472dc2b097d7d88ffc58c7eb6be0e926fda5d — Select fixed packed tag cells for stack reads (15 header additions, one deletion; focused executable test and opening evidence).
Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to the target program.

Predecessor B at f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01: refused at B37457 / P0x196c after 16777217 processed instructions, frame 472 B. The processing stop is the right shift used while selecting the packed tag cell for an LDP. Earlier processing-limit stops at B57216 / P0x1950 and B21395 / P0x195c remain recorded. No predecessor claim or load was repeated.

Lowering: select the same packed cell through constant offsets before extracting its original nibble. Paired cell storage, tag values, stack contents, native instructions and their intervals retain their semantics. Seven focused tests pass. The executable tag test checks every slot at capacities 32, 64, 128, 256, 512 and 1024 bytes, across 256 patterns, and checks the storage is unchanged.

State: saved-and-dropped; error: None.
Candidate source: 912472dc2b097d7d88ffc58c7eb6be0e926fda5d.
Frame evidence: {"request": "post-BZEDvA", "source_commit": "912472dc2b097d7d88ffc58c7eb6be0e926fda5d", "object": "/workspaces/kprog-raw/atetframe284/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o", "sha256": "8529ae41142371b51b8e44a1798ae1f33bebc48c4f46ce2747834ed859a50734", "instructions": 233763, "deepest_direct_access": -456, "first_beyond_512": null, "deepest_first_access": {"B": 475, "opcode": 97, "registers": 161, "offset": -456, "immediate": 0, "source": {"B": 459, "file": "/var/tmp/kprog-tmp/atetframe284/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-356bd9c6f18a2ac29be477f6f6f87157245f29459108eddbae0a26269097cc45-tq8oxjwb/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X9, ARM64_X8, ARM64_X0, ARM64_REG_NONE, ARM64_WIDTH_32, ARM64_AUX_MEM(ARM64_X0, ARM64_MOD_NONE, 0, 0), 0ULL);", "line": 712, "column": 2}}, "out_of_frame_accesses": 0, "offset_histogram": {}}.
Comparisons and verification source: [{"key": "arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA", "post": "post-BZEDvA", "comparison": "different: rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "912472dc2b097d7d88ffc58c7eb6be0e926fda5d", "verify_commit": "f55068655d978551b0ed876817f976d2fa2e3992"}].
Candidate verdicts: [{"request": null, "status": "refused", "log": "/workspaces/kprog-raw/atetframe284/results/atetframe284-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz"}].
Candidate instruction evidence: {"request": "post-BZEDvA", "source_commit": "912472dc2b097d7d88ffc58c7eb6be0e926fda5d", "summary": "/workspaces/kprog-raw/atetframe284/results/atetframe284-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz\trefused\tB23606\tBPF program is too large. Processed 16777217 insn\tprocessed=16777217\tstack=456", "first_refusal": {"B": 23606, "opcode": 127, "registers": 35, "offset": 0, "immediate": 0, "source": {"B": 23472, "file": "/var/tmp/kprog-tmp/atetframe284/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-356bd9c6f18a2ac29be477f6f6f87157245f29459108eddbae0a26269097cc45-tq8oxjwb/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LDP, ARM64_X22, ARM64_X21, ARM64_SP, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), 48ULL);", "line": 19189, "column": 2}}}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Read candidate-instruction-evidence.json and its indexed verdict; continue at that measured instruction without repeating this B load.
Background PIDs: {"generate": "1264944", "completion": "1266441", "load-server": "1271565"}. Raw outputs: /workspaces/kprog-raw/atetframe284. Generation is expected within ten minutes of launch, then the Spark load in 5–15 minutes. Completion deadline: 35 minutes after launch.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe284. Completion lands or saves and removes it. Generation has a 6 GiB limit; the guest has 16 GiB. Transfer port 57284; pod address 10.42.1.20.
The pre-commit opening check initially stopped the test addition; current opening evidence was added and the candidate commit passed. The generation started before that commit was stopped and its log kept as generate-before-candidate-commit.log; the candidate generation records the committed source.
Blockers: no landed acceptance for the named request.
