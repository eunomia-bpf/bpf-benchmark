atetframe281: group ordered stack releases at the measured helper wrapper.

Production candidate commits (saved dependencies until landing):
2c63b47758 — Retain word-copy continuation source for grouped release measurement (15 predecessor source/test paths plus current freeze-open evidence).
f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01 — Group ordered stack releases under eight-byte cursors (10 additions, 7 deletions in arm64_sim_local_bpf.h).
Design basis: kprog/docs/design.md specializes a faithful ISA interpreter to the target native program.

Retained B at df7cce5ecc032e2e4a1f6e416a2809f156a11531: refused at B57216 / P0x1950 after 16777217 processed instructions, frame 472 B. The prior processing-limit record at B21395 / P0x195c and prior interval refusal at B56853 / P0x1a04 remain recorded. The new native mapping was obtained by rendering the saved source against its retained proof object; generated line 19109 is the P0x1950 map lookup. The log ends in the helper wrapper's stack-release byte loop at cursor 63, endpoint 80. It reports max_states_per_insn 33, total_states 1204905, peak_states 1230904.

Lowering change: iterate the clipped release interval with an eight-byte cursor and eight fixed ordered inner offsets. Every byte keeps its independent environment read in ascending order. The same intersecting stack words lose pointer provenance. Native instructions, call arguments, source branches and compare flags are preserved. Six focused stack-release and word-copy tests pass; executable release tests include clipped intervals, partial groups, signed endpoints, ordered values and tag updates. The retained predecessor B received no new claim or load.

State: saved-and-dropped; error: None.
Candidate source: f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01; verification source is recorded per comparison below.
Candidate frame: 472 B; instructions: 223509.
Comparison: [{"post": "post-BZEDvA", "comparison": "different: btf rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "source_commit": "f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01", "verify_commit": "f55068655d978551b0ed876817f976d2fa2e3992", "retained_verdict": null}].
Candidate verdict: refused.
Candidate instruction evidence: {"request": "post-BZEDvA", "source_commit": "f3297fc6e7cd400fa3cff2686b5b675a6cf7ba01", "summary": "/workspaces/kprog-raw/atetframe281/results/atetframe281-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz\trefused\tB37457\tBPF program is too large. Processed 16777217 insn\tprocessed=16777217\tstack=472", "first_refusal": {"B": 37457, "opcode": 119, "registers": 4, "offset": 0, "immediate": 6, "source": {"B": 37095, "file": "/var/tmp/kprog-tmp/atetframe281/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-356bd9c6f18a2ac29be477f6f6f87157245f29459108eddbae0a26269097cc45-1pr96yk7/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LDP, ARM64_X22, ARM64_X21, ARM64_SP, ARM64_REG_NONE, ARM64_WIDTH_64, ARM64_AUX_MEM(ARM64_REG_NONE, ARM64_MOD_NONE, 0, 0), 48ULL);", "line": 19189, "column": 2}, "native_label": "arm64_l_196c:"}}.

Named counts before -> after:
BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0.
Application-wide totals remain with the coordinator census.

Exact next step: Read candidate-instruction-evidence.json and its indexed verdict; continue from that measured instruction without repeating this B load.
Background PIDs recorded at launch: {"generate": "1246729", "completion": "1249044", "load-server": "1254801"}. Raw outputs: /workspaces/kprog-raw/atetframe281. Generation expected within ten minutes of launch, followed by a 5–15 minute Spark load. Completion deadline is 35 minutes after launch. Completed state means generation/completion exited. The transfer server stops after result collection.
Worktree: /var/tmp/kprog-worktrees/kprog-atetframe281; completion lands or saves and removes it. Generation alone has a 6 GiB limit; the guest has 16 GiB. Transfer port 57281; pod address 10.42.1.20.
Blockers: no landed acceptance for the named request.
