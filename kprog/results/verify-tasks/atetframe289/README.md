atetframe289: unsigned scalar-tag normalization at the LDP lowering.

Production candidate: 7658dfaf67887b3397e47fdf2968ab3b14120e6e — Normalize saved scalar tags with unsigned arithmetic.
Saved dependency candidate: b96f997d406b8f33e3432b52c602f63a25ed96cd.
Design basis: kprog/docs/design.md describes a faithful ISA interpreter specialized to the target program.

Retained predecessor verdict: b714e2b883 B refused at B90959 / P0x1974 after 16777217 processed instructions, frame 480 B. b96f997d406b B is bytecode-equivalent and retains that verdict. Earlier 912472dc2b B refused at B23606 / P0x196c after 16777217 processed instructions, frame 456 B. No predecessor claim or load was repeated.

Change: normalize saved scalar tags 11 and 12 using unsigned zero tests and register constraints. Every other byte tag retains its value. Native instructions, stack bytes, pointer tags and value intervals retain their semantics.
Validation: 41 focused tests pass. Exhaustive normalization covers all 256 byte tags; target compilation contains no conditional branch for normalization. Initial test failures and subsequent fixes remain in the raw logs.

State: saved-and-dropped; error: None.
Candidate frame: -480; instructions: 221634.
Comparisons: [{"comparison": "different: rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "7658dfaf67887b3397e47fdf2968ab3b14120e6e", "verify_commit": "f55068655d978551b0ed876817f976d2fa2e3992", "retained_verdict": null}].
Candidate load verdicts: [{"status": "refused", "log": "/workspaces/kprog-raw/atetframe289/results/atetframe289-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz"}].
Candidate first-refusal mapping: {"request": "post-BZEDvA", "source_commit": "7658dfaf67887b3397e47fdf2968ab3b14120e6e", "summary": "/workspaces/kprog-raw/atetframe289/results/atetframe289-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz\trefused\tB14783\tBPF program is too large. Processed 16777217 insn\tprocessed=16777217\tstack=480", "first_refusal": {"B": 14783, "opcode": 127, "registers": 67, "offset": 0, "immediate": 0, "source": {"B": 14778, "file": "/var/tmp/kprog-tmp/atetframe289/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-356bd9c6f18a2ac29be477f6f6f87157245f29459108eddbae0a26269097cc45-3p6oi1hl/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LDP, ARM64_X20, ARM64_X19, ARM64_SP, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), 64ULL);", "line": 19177, "column": 2}, "P": "0x1968"}}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application totals remain with the coordinator census.

Exact next step: Read candidate-instruction-evidence.json and its indexed verdict; continue from the measured instruction without another claim or load of this B.
Background PIDs: {"generate": "1305988", "completion": "1306652", "load-server": "1310942"}. Raw output: /workspaces/kprog-raw/atetframe289.
Generation is expected within ten minutes of launch, followed by the Spark load in 5–15 minutes. Completion deadline: 35 minutes after launch.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe289; completion lands or saves and removes it. Generation is limited to 6 GiB; guest memory is 16 GiB. Transfer port 57289; pod address 10.42.1.20.
Blockers: no landed acceptance for the named request.
