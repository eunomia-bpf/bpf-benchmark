post-BZEDvA at candidate 94b8d06b011a2a45ef0cf006f45aa0d97a32e3c3 was refused on its first indexed Spark load. No production change landed. The external frame stages are identified by hashes in artifact-identity.json; the load used verification source c65d03ba6587a59916d4e33853e8757c12664b10.

Tetragon named request: 0/1 -> 0/1 accepted. Inherited Tetragon cohort: 0/16 -> 0/16. Other applications were untouched. This continuation generated and loaded zero programs; it collected one predecessor verdict. The earlier refused B at atetframe40 retains its own verdict.

Generation and candidate preparation both exited 0. bsame reported different executable material against the retained B. The index claim reserved the new B, one stock-checker load returned refused, and the verdict was durably indexed at 2026-12-05T21:31:22.445922+00:00. The B digest is 267059d0aaed71cd6c9bec571545bc94e16e03220ad3d63b8ece8c28ac50a2cf. Full load context, identity, comparison, claim and compressed checker log accompany this receipt; raw artifacts remain under /workspaces/kprog-raw/atetframe44/.

The checker processed 17,513 instructions and first refused at B543111 (`r2 += r8`): math between map_value pointer and register with unbounded min value is not allowed. DWARF and BTF line information map this instruction to generated source line 3841, column 2. Rendering source in memory from the retained native proof and candidate generator maps that line to P0x474, `bl 0 <bpf_map_delete_elem>`, represented by ARM64_SIM_BPF_CALL_bpf_map_delete_elem(). Preceding native operations include P0x46c, `mov x1, sp`, and P0x470, `ldr x0, [x0]`. No object was compiled or loaded for this mapping recovery. instruction-evidence.json preserves the exact mapping and method.

Compiler measurements: 558,059 instructions, 472-byte frame and 480-byte rounded call chain. These measurements and the refusal belong to this B and candidate identity.

Generation PID 253117 and completion PID 257004 had finished. Recorded transfer-server PID 261922 had no process command line when checked, so no signal was sent. There are no remaining jobs for this step. wt.sh drop saved the candidate and removed its worktree; saved path: /workspaces/kprog-raw/worktrees-saved/kprog-atetframe44-20261205T213541Z. Candidate 94b8d06b01 remains available in the repository object store. No external frame stages were integrated following this refusal.

Exact next step: a separate compiler task should trace R8's interval at B543111 through the helper argument translation for P0x46c-P0x474 and preserve the source stack-offset invariant through spill lowering. Use the recorded B and mapping for analysis; any changed B gets bsame comparison, index claim and at most one first load. Continue the other fourteen only after the named change gains and lands. Genuine semantic refusals retain their verdicts.

Blocker for landing: this candidate has no acceptance gain. External blockers: none. This measured-refusal step is complete.
