# Tetragon event_execve native instruction classification

`event_execve` has a P-side incompatibility with the stock verifier memory policy.
The frozen native object calls `bpf_get_current_task` at `0x56` (relocation at
`0x57`), adds `0xb00` at `0x5b`, tests the result at `0x61`, and directly loads
`(%rax)` at `0x77` on the negative-result branch. The earlier map lookup at
`0x3b` has a non-null continuation to this block. These instructions are in
`native-instructions.txt`; `receipt.json` identifies the input and linked object.

The stock helper prototype in `kernel/trace/bpf_trace.c:760` declares
`bpf_get_current_task` as `RET_INTEGER`. Its returned value has scalar type;
addition and a sign test retain that type. The direct read therefore requires a
memory access through a scalar. `kernel/bpf/verifier.c:7931` rejects memory
accesses without an admissible pointer type. The adjacent BTF helper has a
different symbol and prototype; this native object calls the integer helper.
The classification uses native instructions and kernel prototypes. The retained
verifier run stopped at a B-stack write, before this downstream access.

| Application | Programs | Accepted before | Accepted after | After record |
| --- | ---: | ---: | ---: | --- |
| Tetragon, named event_execve | 1 | 0 | 0 | Retained refusal; production source unchanged |
| Tetragon, application baseline | 118 | 17 | 17 | Retained baseline: 100 refused and 1 missing |

The named retained refusal and full log are included. This task made no new
verifier load and claims no newly observed downstream rejection. The current
worktree's unmodified generator produced pre-PEI MIR with 52 ordinary 8-byte
slots, 149 8-byte spill slots, and 902 4-byte spill slots aligned to 8 bytes
(8824 aligned bytes before whole-word packing; `baseline-slots.json`).
An exploratory volatile-tag-word candidate was stopped after the P-side
classification, saved under the raw directory, and removed from the worktree.
No production change is part of this receipt.

The task meets its P-side recording outcome. The next step is for the
coordinator to retain this named refusal in the census. P remains frozen.
Raw logs and the stopped diagnostic records: `/workspaces/kprog-raw/xexecve/`.
