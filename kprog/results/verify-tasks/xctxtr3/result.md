Task xctxtr3 result

Named Tracee cohort: before 0 accepted / 5 refused; candidate 264001718d 0 / 5; candidate 4d8530d1e0 0 / 5. Each candidate generated five B with zero generation errors. Ten changed B were compared with bsame.py, claimed, loaded once, added to the durable index and looked up successfully. The original native P SHA-256 agrees with the predecessor receipt for all five requests.

Saved production candidates:
- 264001718d: Preserve x86 entry context offsets across native stack cells.
- 4d8530d1e0: Retain native width in proven x86 context word reads.
Combined production diff: two files, +57/-9. Production landed: none. Saved patches: /workspaces/kprog-raw/worktrees-saved/kprog-xctxtr3-20261204T071541Z/. Full combined diff: /workspaces/kprog-raw/xctxtr3/candidate.patch.

The existing ABI analysis carries EntryPointer offsets through registers, exact native stack cells, LEA, immediate arithmetic, direct calls and joins. Partial, overlapping and unknown stores discard cell facts. Possible helper writes discard affected facts. Scalar context MOV reads use the immutable entry base only when all incoming native call contexts prove the same effective address. The focused checks cover spills, partial registers, overlapping and unknown stores, joins and helper write ranges.

At 264001718d, all five B first refuse at B224491, a 64-bit context read through an advanced pointer. P is native-proof 0x3008: mov rax,QWORD PTR [rbx], reading [80,88). The earlier native-proof 0x2d0b: mov ecx,DWORD PTR [rbx] reads [80,84); B206779 reads that same interval from entry+80.

At 4d8530d1e0, each generated B has B206354 reading u32 from entry+80 for P 0x2d0b, and B223899 reading u64 from entry+80 for P 0x3008. Each first verdict is an instruction-processing-limit refusal at B209219 (r1 = r9), source-associated with P 0x2da6: test eax,eax. This refusal has no failing memory-access interval. Each log records processed 16777217 (limit 16777216), max_states_per_insn 57, total_states 443051, peak_states 14393 and stack depth 480. The stock checker retains every refusal. Generated read correspondence and the first verdict are separate evidence.

Exact next step: restore the two saved patches in a new task worktree and address the static state growth leading to B209219. Start from kprog/x86/micro-prog/x86_abi.py, kprog/x86/micro-prog/generate_micro_sim_proofs.py and kprog/x86/x86_sim_local_bpf.h, with /workspaces/kprog-raw/xctxtr3/round2/context-read-evidence.json and the five round2 verdict logs named in programs.tsv. Regenerate the same five requests; compare each with its retained round2 B and use the verdict index before any first load. Admission to master still requires an acceptance gain.

Raw records: /workspaces/kprog-raw/xctxtr3/ and its round2/ directory. The task worktree was saved and removed. There are no running generation/load processes, pending claims or expected finish times. The remaining blocker is static checker state growth; no infrastructure blocker was observed.
