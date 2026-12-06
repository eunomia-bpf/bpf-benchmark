Constant iterator extent for counted byte copies

Named Tracee request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate: 5d5d3d54a4f60c6469a749317395cf8ad854c60b — Use a constant iterator extent for counted byte copies.
Restored chain: ee2c0f6561, ccd43abd8a, 99eb3f6ebe, 82312ab61b. Candidate verification source: 5d5d3d54a4f60c6469a749317395cf8ad854c60b.
Landing: unlanded; worktree: drop.

The aframe231 driver completed before this session. B at 82312ab61b retains its indexed refusal at B18544 after 16777217 processed instructions, with frames 464+40 B. Its log is /workspaces/kprog-raw/aframe231/results/aframe231-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz. The existing verdict was read without a new claim or load; its transfer server had exited.

B18544 maps through BTF generated line 43347 to counted-copy dispatch at P0x33c4. Its native loop compares X15/X16, reads [X14,X16], stores [X8,X16], and exits at the first zero or native bound. The candidate generated source retains that same instruction mapping; native-copy.txt records the retained proof disassembly. The earlier b6ed7bcda4 diagnostic has 33570 visits at the iterator source line. Those counts describe that earlier B and identify a shared copy site; B18544 identifies the current exhaustion path.

The sole static copy helper now expresses its iterator as 0..4095, testing the existing native bound before each access. It preserves byte order, each recovered-read choice, destination writes, both exits and return values. This follows design.md's faithful ISA interpreter sentence. Focused differential checking passes 65536 cases covering every bound 0..4095, scalar-address mode, fault choices and both return modes; reads, choice counts, complete destination bytes and results match. Generation runs one process under 6 GiB on CPUs 8-19; guest loads run outside that limit.

Candidate status: refused. Comparison: different: rel .rel.text sec .text. Claim exit: 1.
Verdict summary: /workspaces/kprog-raw/aframe232/results/aframe232-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz	refused	B11524	BPF program is too large. Processed 16777217 insn	processed=16777217	stack=464+40.
Counts before -> after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application counts inherit the supplied baseline plus the named landed gain; no census was run.

Exact next step: Summarize the new indexed verdict with vlog.py, map its first refusal to BTF and the retained proof object, and continue at that instruction. Restore the saved production chain only for the next change.
PIDs: {'generate': '297796', 'server': '297797', 'finish': '300264'}. Raw output: /workspaces/kprog-raw/aframe232/. Generation started around 2026-12-06T20:00Z and normally takes 5-10 minutes; transfer and first load add 5-10 minutes. The driver ends after 25 minutes. Expected archive: /workspaces/kprog-raw/aframe232/aframe232-000-result.tar.gz. Relay result: spark-relay/res/aframe232-1.out. Remote worker PID/log: /home/yunwei37/kprog-verify/aframe232/worker.pid and worker.log. The driver stops its own transfer server after collection.
Blocker: none.
