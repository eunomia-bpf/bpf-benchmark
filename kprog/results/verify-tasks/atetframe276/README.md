atetframe276: expand the fixed native byte comparison domain for post-JJoagQ.

Candidate afe8051b814c3c89a57cf8d0b8e1ced37b1d074f — Expand the fixed native byte comparison domain.
Design basis: kprog/docs/design.md specialization step 2, compile-time specialization of the faithful interpreter I to P produces B for the standard checker. Restore saved e23b04b3c54 source, then expand small fixed comparison domains while retaining the unsigned source-length exit inside each iteration. The named comparison has 100 iterations. Original access order, exits, counter values and NZCV updates remain. Large source bounds retain compact induction.
Validation: six focused induction tests and two helper-release tests passed. They cover read order, early exits, unsigned 64-bit length boundaries, counter values, flags, alternate entries and source recognition.
Retained prior verdicts: B at 30345d3cfa refused at B60069/P0x1b34 after 8,321,052 processed instructions, frame 416 B; B at e23b04b3c54 refused at B60181/P0x1b34 after 8,992,334 processed instructions, frame 416 B. Both reached jump sequence 65,537. The latter location follows the byte load. Prior verdicts were not reloaded.
Stage: generation; verdict: pending; action: pending.
Measured new B: {}
Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Counts cover this task's named requests.
Verification commit: c65d03ba6587a59916d4e33853e8757c12664b10.
Raw output: /workspaces/kprog-raw/atetframe276/.
Processes: {"generation.pid": "1208929", "pipeline-driver.pid": "1209546", "pipeline.pid": "1209548"}. Expected /workspaces/kprog-raw/atetframe276/atetframe276-001-result.tar.gz and pipeline-state.json; normally within 25 minutes of 2026-12-07T05:53Z.
Exact next step: Read pipeline-state.json and pipeline.error if present. The detached pipeline compares the generated B against the retained atetframe274 B, stops on same or retained/busy index status, loads a reserved changed B once, indexes the verdict, measures the instruction, and lands on acceptance or saves and drops on refusal. Collect only the outstanding first verdict under the existing claim. Do not regenerate or reload a completed B.
Blockers: generation or first-load output pending.
