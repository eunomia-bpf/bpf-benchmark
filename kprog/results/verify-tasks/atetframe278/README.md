atetframe278: record the completed post-JJoagQ candidate verdict and native instruction mapping.

Candidate afe8051b814c3c89a57cf8d0b8e1ced37b1d074f — Expand the fixed native byte comparison domain (saved, unlanded).
Verification source: c65d03ba6587a59916d4e33853e8757c12664b10.
The atetframe276 pipeline completed, indexed one refusal, saved its candidate and removed its task worktree. Its retained comparison.txt reports a different B. This session read the completed verdict and used a read-only index lookup; generations 0, claims 0, loads 0.
B at afe8051b814c3c89a57cf8d0b8e1ced37b1d074f was refused at the instruction-processing limit: processed 16,777,217 (limit 16,777,216), stopping instruction B7821, frame 416 bytes. The stopping operation stores one byte at R2+11 during helper stack-byte release. The recorded checker message is "BPF program is too large. Processed 16777217 insn".
BTF maps B7789 through B8001, including B7821, to generated C line 18703, ARM64_SIM_BPF_CALL_bpf_map_lookup_elem(). The ordered native instruction and BTF sequences map that call to P0x1900 in filter_char_buf_equal. P0x18fc prepares X1 from SP+12, P0x1900 is the first lookup, P0x190c is the second lookup, P0x1910 compares X0 with zero and P0x1914 computes CSET. instruction-evidence.json and native-location.txt retain the mapping evidence.
Earlier B at 30345d3cfa was refused at B60069/P0x1b34 after 8,321,052 processed instructions, frame 416 bytes, jump sequence 65,537. B at e23b04b3c54 was refused at B60181/P0x1b34 after 8,992,334 processed instructions, frame 416 bytes, jump sequence 65,537. These verdicts remain recorded with their B.
The current candidate's recorded refusal is the processing limit at P0x1900. The task's conditional change for a continuing jump-sequence stop at P0x1b34 therefore does not apply. This step makes no production change and lands no candidate. The named request remains refused.

Named application counts before -> after:
BCC 0/0 -> 0/0
Cilium 0/0 -> 0/0
Katran 0/0 -> 0/0
OTel 0/0 -> 0/0
Tetragon 0/1 -> 0/1
Tracee 0/0 -> 0/0

Raw receipt: /workspaces/kprog-raw/atetframe278/.
Retained object, first-load log and capture: /workspaces/kprog-raw/atetframe276/; the full capture is results/atetframe276-001/full-state.log.gz.
Exact next step: Analyze the existing full-state capture for state frequency and predecessor paths at the P0x1900 helper stack-byte release. Restore saved candidate afe8051b814c3c89a57cf8d0b8e1ced37b1d074f in a fresh task worktree and select the next semantics-preserving lowering from those measured paths; preserve P accesses and a frame of at most 512 bytes. Generate only the named refused request for that changed candidate, compare its B with the retained B and obtain at most its first indexed verdict.
Background jobs started by this session: none. Workspace address read: 10.42.1.20.
Blockers: none for this completed verdict-mapping step; named acceptance remains outstanding.
