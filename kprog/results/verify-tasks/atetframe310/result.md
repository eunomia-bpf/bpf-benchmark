atetframe310: native word-copy lowering across alignment padding.

Production commits (candidate source):
9815b3f041 Preserve the invariant native word-copy bound at comparisons (restores b6576fdb1a on current master).
4007a95e093f359425e4ed0173490465184408af Recognize alignment padding before native word-copy loops.
Design: faithful ISA interpreter specialized to P, without inserted runtime checks.
P0x19b0 initializes W9, P0x19b4 is a NOP, and P0x19b8 begins the word-copy loop. Recognition now includes alignment padding while retaining contiguous addresses and single-entry requirements. Native W wrapping, ordered accesses, architectural registers and compare flags keep their representation. Both copy loops use the existing invariant-bound ALU-copy lowering.

Prior B at b6576fdb1a: refused, 16,777,217 processed, first refusal B75235 / P0x1968, stack 472 B; most-visited B13542 / P0x19b8, 241 visits. This task loads that B zero times. Its verdict remains indexed by atetframe306.
Eight focused semantic suites pass, including four word-copy tests and 32,776 ordered-overlap/register/flag cases. Generation captures two recognized native-counter sites.

State: first verdict recorded; candidate saved and worktree removed.
/workspaces/kprog-raw/atetframe310/results/atetframe310-001/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA.log.gz	refused	B123173	The sequence of 65537 jumps is too complex.	processed=3416031	stack=472; most-visited [{"B": 123166, "opcode": 191, "registers": 5, "offset": 0, "immediate": 0, "source": {"B": 123166, "file": "/var/tmp/kprog-tmp/atetframe310/gen/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/cache/.build-32f4df80030ff76076e86bd22bad00abb6b1fa913fbed61edea19bb8c2217cd2-rtbwx053/generated/trusted_arm64.bpf.c", "source": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X12, ARM64_X0, ARM64_X11, ARM64_REG_NONE, ARM64_WIDTH_8, ARM64_AUX_MEM(ARM64_X11, ARM64_MOD_NONE, 0, 0), 0ULL);", "line": 20734, "column": 2}, "visits": 2984, "P": "0x1b7c"}]; saved /workspaces/kprog-raw/worktrees-saved/kprog-atetframe310-20261207T105823Z
removed /var/tmp/kprog-worktrees/kprog-atetframe310

Verification-tool source: 4007a95e093f359425e4ed0173490465184408af (kprog/verify/verify_guest.py).

Named application counts (accepted/total): BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts belong to the coordinator census.
Exact next step: Use candidate-loop-evidence.json to select the next measured lowering cause. Restore 9815b3f041 and 4007a95e09 in a fresh task worktree on current master; keep each indexed verdict and load only changed B once. For a busy reservation, collect its owner verdict first.
Raw outputs: /workspaces/kprog-raw/atetframe310/. Transfer endpoint: http://10.42.1.20:57310/.
Completion PID 1441466, deadline 2026-12-07T11:09:52.940243+00:00.
