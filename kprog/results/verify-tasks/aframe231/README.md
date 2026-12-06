Field-load scalar and flag expression lowering

Named Tracee request: arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.
Restored production chain: ee2c0f6561 (counted-copy sharing), ccd43abd8a (single typed helper), 99eb3f6ebe (counted byte-copy specialization).
New production candidate: 82312ab61b0f24fec201fed748602a16d37faf74 — Preserve ordinary scalar expressions through field-load comparisons.
Verification source: 82312ab61b0f24fec201fed748602a16d37faf74. Landing: unlanded; worktree: drop.

The aframe223 driver completed. B at 2f8a0e970622985d8b4ec1a0dd0683ce86e1ab63 retains its indexed refusal at B24271 after 16777217 processed instructions, stack depth 464+40 B, max states per instruction 72, total states 1488056 and peak states 38255. Its log is /workspaces/kprog-raw/aframe223/results/aframe223-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz. No claim or load of that B was repeated.

B24262-B24269 implements the native comparison P0x3a08 cmp x27,x8 and P0x3a0c b.eq P0x3a2c; B24267 is the generated Z identity, and B24271 is on the following comparison path. Mapping uses BTF from the retained B and disassembly from its trusted_arm64.proof.o. The earlier diagnostic at b6ed7bcda4 has 456217 captured visits: caller 345118, helper 111099; scalar/Z identity sites account for 8701 visits over 67 source groups. These suffix counts belong to that earlier B; the instruction at the processing limit identifies the path at exhaustion.

The candidate removes the redundant scalar and Z identity materialization around field-load diamonds, keeping ordinary scalar expressions and the existing fused comparison. Native operands, all NZCV flags and branches remain represented. The previously specialized counted-copy helper remains the sole static helper. This follows design.md's faithful ISA interpreter sentence. Focused C differential checking passed 200000 64-bit EQ/NE branch and complete NZCV cases; Python compilation passed. Candidate generation uses one process under 6 GiB on CPUs 8-19. First loads use a 16 GiB Spark guest outside that limit.

Current candidate status: refused. Comparison: different: rel .relkprobe/trusted sec kprobe/trusted. Claim exit: 1. Verdict log: /workspaces/kprog-raw/aframe231/results/aframe231-000/arm64_qemu_corpus_19700101_000002_713901-post-HZ4h1r.log.gz.
Counts before -> after: named Tracee 0/1 -> 0/1; Tracee 139/169 -> 139/169; arm64 263/349 -> 263/349. Application totals inherit the supplied baseline plus a named landed gain; no census was run.

Exact next step: Summarize the newly retained verdict with vlog.py and map its first refusal to the retained proof object and BTF. Continue from that instruction; restore saved candidates only for the next semantics-preserving change.
Raw output: /workspaces/kprog-raw/aframe231/. PIDs: {'generate': '282614', 'server': '282615', 'finish': '285339'}. The generation started at approximately 2026-12-06T19:46Z and normally takes about 5-10 minutes; the Spark transfer and first load add about 5-10 minutes. The finite driver stops after 25 minutes and records finish-error.txt on an interrupted step. Expected archive: /workspaces/kprog-raw/aframe231/aframe231-000-result.tar.gz. Relay result: spark-relay/res/aframe231-1.out; remote worker: /home/yunwei37/kprog-verify/aframe231/worker.pid. The driver stops only its own transfer server after collection.
Blocker: none. No timing or paper work was performed.
