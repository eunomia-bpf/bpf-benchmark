atetframe274: direct finite comparison induction for post-JJoagQ.

Candidate e23b04b3c54acc063cffbb777fe97404fdad7648 — Lower the finite native byte comparison as a direct induction.
Design basis: kprog/docs/design.md specialization step 2, specialize the faithful interpreter I to P and submit B to the standard checker. Restore candidate 30345d3cfa, then lower the existing unsigned minimum of full-width X10 and source cap 100 as a direct finite induction with four-way partial unrolling. Original accesses, exit order, counter and NZCV updates remain. Eight focused comparison and helper-release tests passed.
Prior B at 30345d3cfa refused at B60069 / P0x1b34, numeric iterator next; processed 8321052; frame 416 B; jump sequence 65537. This verdict remains indexed and was not reloaded.
Stage: complete; verdict: refused; action: drop.
Measured new B: {"last_instruction": 60181, "loads": 1, "location": {"B": 60174, "file": "/var/tmp/kprog-tmp/atetframe274/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/cache/.build-2a3e6b5dc6e12476a2e826997638eada912e5de410ada46fbfb943da0271ab5e-tuwbe_wt/generated/trusted_arm64.bpf.c", "line": 20507, "text": "\tARM64_SIM_RUN_KNOWN_OP3(ARM64_OP_LOAD, ARM64_X12, ARM64_X0, ARM64_X11, ARM64_REG_NONE, ARM64_WIDTH_8, ARM64_AUX_MEM(ARM64_X11, ARM64_MOD_NONE, 0, 0), 0ULL);"}, "processed": 8992334, "source_commit": "e23b04b3c54acc063cffbb777fe97404fdad7648", "stack_bytes": 416, "verdict": "refused"}
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. These are this task's named-request counts.
Verification commit: c65d03ba6587a59916d4e33853e8757c12664b10.
Landing: pending or saved candidate; see pipeline state.
Raw output: /workspaces/kprog-raw/atetframe274/.
Processes: {"generation.pid": "1192465", "pipeline-driver.pid": "1193075", "pipeline.pid": "1193077", "server.pid": "1196854"}. Completed services are stopped.
Exact next step: Use measured-result.json and its native mapping to select the next semantics-preserving lowering at the first refusal. Restore saved candidate e23b04b3c54acc063cffbb777fe97404fdad7648 in the continuation task worktree.
Blockers: none.
