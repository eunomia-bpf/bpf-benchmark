atetframe268: helper release finite native prefixes.

Production candidate b6a711aa02aaacb365fa50eca742294a8c417bfa — Specialize arm64 helper release to native frame prefixes.
The source layout proves SP in {-224,-208} at P0x1900/P0x190c/P0x1918; arena size 288 gives 64/80-byte release prefixes. The specialization retains independent full-domain reads in ascending byte order and scalar tag clearing. Unknown aliases keep generic release.
Eight focused tests passed. Pipeline stage: complete; verdict: refused; action: drop. Measured result: {"last_instruction": 60089, "location": {"B": 60084, "file": "/var/tmp/kprog-tmp/atetframe268/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/cache/.build-3570ba2ba1e7c08b796f8299b63b53700465eed5a4454528a1f41b7106d294a7-etpd45fb/generated/trusted_arm64.bpf.c", "line": 20487, "text": "bpf_for(__a64_compare_iter, 0, __a64_compare_limit) {"}, "processed": 8909355, "stack_bytes": 416}.
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0.
Verification commit: c65d03ba6587a59916d4e33853e8757c12664b10.
Raw output: /workspaces/kprog-raw/atetframe268/.
Exact next step: Use the candidate verdict and its first refusal location to choose the next lowering step; saved candidate remains available by hash.
