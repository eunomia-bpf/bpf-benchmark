Packed copy exit interval and native instruction mapping

Named request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Production candidate: 77caa26f579465b6a39a5e5f59a423d739b938fe — Bound packed copy exit temporaries to their native range.
Verification-tool source: 77caa26f579465b6a39a5e5f59a423d739b938fe. Worktree: drop. Candidate remains unlanded until a named acceptance.

The aframe243 collection was already complete. B at 3af5bae467 retains refusal at B17963, processed 16777217, frames 464+40 B; no repeated claim or load. The first refusal maps through BTF to generated line 42086 and native P offset 0x321c, ldr x12, [x12], after native 0x3214 computes x25+24. Regeneration of source text from the retained native proof matches all 4492 emitted source-line records. Static instruction slots: aframe235 helper 87, main 35915, total 36002; aframe243 helper 70, main 35959, total 36029. Prior full-run group counters describe B at 141536d225 only. The recorded refusal is the processing limit. Kernel round_up_stack_depth uses 16 bytes when JIT is requested (512 combined), otherwise 32 (544 combined); no stack refusal was recorded.

The candidate retains the joint copy-coordinate and native-loop-exit change and narrows its packed exit temporary to 32 bits. Count <=4095 and byte <=255 imply packed exit <=1048575, a 20-bit value; the 64-bit return zero-extends exactly. Every native read, fault choice, destination byte and return stays the same. Design: design.md's faithful ISA interpreter specialized to P and submitted to the stock checker. Frozen-path openings cite instruction-evidence.json.

Validation: PASS 393216 bound, scalar-address, fault-choice and exit-mode differential cases. Cases cover all bounds 0..4095, both address and return modes, wraparound and low-address boundaries, and four read/fault fixtures. Return, read count, choice count and all destination bytes match. Python syntax, generation-shell syntax and diff whitespace checks pass.

Candidate status: {"refused": 1}.
Checker summary: /workspaces/kprog-raw/aframe244/results/aframe244-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz	refused	B19573	35959: frame1: R1=map_value(map=bufs,ks=4,vs=32768,smin=umin=smin32=umin32=12288,smax=umax=smax32=umax32=16383,var_off=(0x3000; 0xfff)) R2=scalar(id=1329238,smax=-1,umin=0x8000000000000000,var_off=(0x	processed=16777217	stack=464+32.
Counts before -> retained after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Totals are supplied census values plus a named landed gain; no census run.

Exact next step: Keep the indexed verdict for this candidate. Map its first refusal and read the compiled helper frame and instruction count; use a single full-run diagnostic on this B if new dynamic source-group counts are needed. Earlier counters belong to B at 141536d225.
Workspace PIDs: {"finish": "405821", "generate": "405809", "server": "405815"}. Expected archive: /workspaces/kprog-raw/aframe244/aframe244-000-result.tar.gz; generation status: /workspaces/kprog-raw/aframe244/generate.rc. Remote PID/log: /home/yunwei37/kprog-verify/aframe244/worker.pid and worker.log. Relay: spark-relay/res/aframe244-1.out and .rc. Transfer server: 10.42.1.20:20244. Generation normally takes 5-10 minutes; transfer and load add 5-10 minutes. The collector has a 25-minute deadline; it stops only its own transfer server after collection. Generation alone has a 6 GiB limit; the guest has 16 GiB outside that limit.
Blocker: none; collection pending if candidate status is empty.
