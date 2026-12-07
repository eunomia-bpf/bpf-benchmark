atetframe286: compose fixed shifts for packed stack-tag reads.

Production candidate (saved dependencies until landing):
b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a — Compose fixed shifts for packed stack tag reads; retains saved candidate 912472dc2b source and tests.
Design basis: kprog/docs/design.md specifies a faithful ISA interpreter specialized to the target program.

Predecessor B at 912472dc2b097d7d88ffc58c7eb6be0e926fda5d: refused at B23606 / P0x196c after 16777217 processed instructions, frame 456 B. The processing stop is the variable right shift while extracting the packed tag nibble for an LDP. Earlier processing-limit stops remain recorded in atetframe284. No predecessor claim or load was repeated.

Lowering: select the same packed tag nibble through four fixed shifts and scalar bit selections. Paired cell storage, tag values, stack contents, native instructions and their intervals retain their semantics. Forty focused tests pass, including every tag slot at capacities 32, 64, 128, 256, 512 and 1024 bytes across 256 patterns, with storage unchanged.

State: saved-and-dropped; error: None.
Candidate source: b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a.
Frame evidence: {"request": "post-BZEDvA", "source_commit": "b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a", "object": "/workspaces/kprog-raw/atetframe286/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/trusted_arm64.bpf.o", "sha256": "82d212a2a27ff49831926f002136c2065d2863037f42724e62f137e3fb97f933", "instructions": 224693, "deepest_direct_access": -480, "first_beyond_512": null, "deepest_first_access": {"B": 19, "opcode": 122, "registers": 10, "offset": -480, "immediate": 0, "source": {"B": 1, "file": "/var/tmp/kprog-tmp/atetframe286/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-356bd9c6f18a2ac29be477f6f6f87157245f29459108eddbae0a26269097cc45-ns5ltaff/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_ENTRY_RAW(ctx);", "line": 276, "column": 2}}, "out_of_frame_accesses": 0, "offset_histogram": {}}.
Comparisons and verification source: [{"key": "arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA", "post": "post-BZEDvA", "comparison": "different: btf rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a", "verify_commit": "f55068655d978551b0ed876817f976d2fa2e3992"}].
Candidate verdicts: [{"request": null, "status": "refused", "log": "/workspaces/kprog-raw/atetframe286/results/atetframe286-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz"}].
Candidate instruction evidence: {"request": "post-BZEDvA", "source_commit": "b714e2b883eeb12cc1bcd5133c82e5afcf13cc7a", "summary": "/workspaces/kprog-raw/atetframe286/results/atetframe286-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz\trefused\tB90959\tBPF program is too large. Processed 16777217 insn\tprocessed=16777217\tstack=480", "first_refusal": {"B": 90959, "opcode": 183, "registers": 1, "offset": 0, "immediate": 1, "source": {"B": 90791, "file": "/var/tmp/kprog-tmp/atetframe286/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-356bd9c6f18a2ac29be477f6f6f87157245f29459108eddbae0a26269097cc45-ns5ltaff/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LDP, ARM64_X30, ARM64_X25, ARM64_SP, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), 16ULL);", "line": 19213, "column": 2}, "P": "0x1974"}}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Read candidate-instruction-evidence.json and its indexed verdict; continue at that measured instruction without repeating this B load.
Background PIDs: {"generate": "1279531", "completion": "1279887", "load-server": "1285431"}. Raw outputs: /workspaces/kprog-raw/atetframe286. Generation is expected within ten minutes of launch, then the Spark load in 5–15 minutes. Completion deadline: 35 minutes after launch.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe286. Completion lands or saves and removes it. Generation has a 6 GiB limit; the guest has 16 GiB. Transfer port 57286; pod address 10.42.1.20.
The first grouped test invocation reported two import-path errors. Adding the existing test directory to PYTHONPATH ran all forty tests successfully. Both logs remain recorded.

Blockers: no landed acceptance for the named request.
