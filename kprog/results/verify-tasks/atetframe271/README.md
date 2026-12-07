atetframe271: preserve the explicit native comparison cap.

Production candidate 30345d3cfab4b77abd9421f4692c0ca93508de2d — Expose the native compare length cap as an unsigned minimum.
Retain b6a711aa02 native helper release and return-dependency source. P0x1b34 compares a zero-based counter with X10 and the source cap; the full-width unsigned minimum with 100 is selected before narrowing. Original accesses, exits, counter and NZCV updates stay in order. Eight focused tests passed.
Prior B at b6a711aa02: refused at B60089, P0x1b34 numeric iterator; processed 8909355; frame 416 B; jump sequence limit 65537.
Stage: complete; verdict: refused; action: drop.
Measured candidate result: {"last_instruction": 60069, "loads": 1, "location": {"B": 60063, "file": "/var/tmp/kprog-tmp/atetframe271/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/cache/.build-cf012211c64850ca91d9cd3d5ca95f15c13d9cc6c7a163e7b2ceb77b49442a6c-v90jvq3k/generated/trusted_arm64.bpf.c", "line": 20485, "text": "bpf_for(__a64_compare_iter, 0, __a64_compare_limit) {"}, "processed": 8321052, "source_commit": "30345d3cfab4b77abd9421f4692c0ca93508de2d", "stack_bytes": 416, "verdict": "refused"}
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0.
Verification commit: c65d03ba6587a59916d4e33853e8757c12664b10.
Raw output: /workspaces/kprog-raw/atetframe271/.
Exact next step: Use measured-result.json and the retained instruction mapping to choose the next semantics-preserving lowering at the first refusal; restore saved candidate 30345d3cfab4b77abd9421f4692c0ca93508de2d in the next task worktree.
