Arm64 Tetragon post-BZEDvA fixed-release lowering, 2026-12-06T19:30:55.930757+00:00.

Predecessor 9cc0428f1066c029896ddd2c76fa91eb32adf0af completed generation and comparison: 194,845 instructions, direct frame 592 B, 71 ordered-MIR objects (19 ordinary and 52 spill), 2,080 direct accesses below fp-512. First excess B361/fp-520 maps to generated line 512/P0x4c. First deepest B20880/fp-592 maps to generated line 5232/P0x628 (stp x20, x19, [sp, #112]). Its worktree was saved/dropped; no claim or load occurred. predecessor-frame-evidence.json preserves the measurements.

Candidate e15887d196cd9c13a3fbf73867784e1094d76e8d: Expand constant positive SP releases into ordered byte operations. Restore the retained 8d967d155b route. Constant positive immediate additions from SP to SP, including P0x159c/P0x1978 (add sp, sp, #80), expand the exact maximum release length into independent byte inputs and writes in ascending order, followed by the same tag resets. The cursor is absent from this path. Unsigned SP addition and the existing signed release condition preserve wrapped endpoints. No additional semantic acceptance condition is introduced. Design basis: design.md step 2 specializes faithful interpreter I to P, compiles B and submits B to the stock checker.

Focused validation: 61 tests pass. The compiled release-equivalence test covers all old/new endpoint pairs -500..4, signed-limit pairs, six constant positive sizes (1, 8, 16, 32, 80, 496), clipped intervals and signed wrapping endpoints. Production diff +1820/-310; tests and freeze evidence +1082/-0. Verification source c65d03ba6587a59916d4e33853e8757c12664b10. Retained B at 8d967d155b keeps its refusal at B159438/P0x1590 after 16,777,217 processed instructions, direct frame 512 B.

New B: 233,074 instructions; direct frame 504 B; 0 accesses below fp-512; ordered MIR {"count": 60, "bytes": 504, "kinds": {"default": 19, "spill-slot": 41}}.
deepest_first_access: B1234/fp-504, generated line 4903, P0x5b4.
Comparison with retained B: different: btf rel .relkprobe/trusted sec kprobe/trusted.

B at e15887d196cd9c13a3fbf73867784e1094d76e8d: refused; /workspaces/kprog-raw/atetframe210/results/atetframe210-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B231568	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=504

Pipeline state: complete; completion: {"state": "verdict-indexed", "worktree": "drop", "accepted": false, "source_commit": "e15887d196cd9c13a3fbf73867784e1094d76e8d"}. Claim: reserved; ordinary loads: 1. Named-cohort counts before -> recorded after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel and Tracee each 0/0 -> 0/0. Application totals remain with the coordinator census.

Exact next step: Read load-results.json and its vlog summary. Map the first refusal through the retained BTF and source-line anchors, then make a semantics-preserving change at that measured native instruction in a new task worktree. Keep the indexed verdict and use only requests without retained acceptance.
Blocker: The named request has no accepted landed B.

Completion recorder PID 267916. Completion receipt hash is in completion-receipt-commit.log.
