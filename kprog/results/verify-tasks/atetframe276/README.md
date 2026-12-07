atetframe276: expand the fixed native byte comparison domain for post-JJoagQ.

Candidate afe8051b814c3c89a57cf8d0b8e1ced37b1d074f — Expand the fixed native byte comparison domain.
Design basis: kprog/docs/design.md specialization step 2, compile-time specialization of the faithful interpreter I to P produces B for the standard checker. Restore saved e23b04b3c54 source, then expand small fixed comparison domains while retaining the unsigned source-length exit inside each iteration. The named comparison has 100 iterations. Original access order, exits, counter values and NZCV updates remain. Large source bounds retain compact induction.
Validation: six focused induction tests and two helper-release tests passed. They cover read order, early exits, unsigned 64-bit length boundaries, counter values, flags, alternate entries and source recognition.
Retained prior verdicts: B at 30345d3cfa refused at B60069/P0x1b34 after 8,321,052 processed instructions, frame 416 B; B at e23b04b3c54 refused at B60181/P0x1b34 after 8,992,334 processed instructions, frame 416 B. Both reached jump sequence 65,537. The latter location follows the byte load. Prior verdicts were not reloaded.
Stage: complete; verdict: refused; action: drop.
Measured new B: {"last_instruction": 7821, "loads": 1, "location": {"B": 7789, "file": "/var/tmp/kprog-tmp/atetframe276/gen/arm64_qemu_corpus_19700101_000003_665543-post-JJoagQ/cache/.build-a1dd74c6c68f619da2eb0054f4362774b16a02d9e0fdfcfb6947125b251f9894-6hobfwuf/generated/trusted_arm64.bpf.c", "line": 18703, "text": "\tARM64_SIM_BPF_CALL_bpf_map_lookup_elem();"}, "processed": 16777217, "source_commit": "afe8051b814c3c89a57cf8d0b8e1ced37b1d074f", "stack_bytes": 416, "verdict": "refused"}
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Counts cover this task's named requests.
Verification commit: c65d03ba6587a59916d4e33853e8757c12664b10.
Raw output: /workspaces/kprog-raw/atetframe276/.
Processes: {"generation.pid": "1208929", "pipeline-driver.pid": "1209546", "pipeline.pid": "1209548", "server.pid": "1212779"}. Completed pipeline services are stopped.
Exact next step: Read measured-result.json and its native mapping; choose the next semantics-preserving lowering at that instruction. Restore saved candidate afe8051b814c3c89a57cf8d0b8e1ced37b1d074f in the next task worktree.
Blockers: none.
