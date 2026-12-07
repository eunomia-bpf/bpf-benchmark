atetframe338: reconstruct the native byte-search pointer from base and position.

Candidate source and verification-tool commit: f18d24b0deefe09106ac2662c5b4f3f30a7049f8.
Production change: X9=X20+X8 modulo 2^64 after the existing X8 update at P0x1b64. Single entry initializes X9=X20 and X8=0; the recognized inner comparison preserves them. Native read order, full-width arithmetic, exits and NZCV are preserved.
Design sentence: a faithful ISA interpreter specialized to the target program (kprog/docs/design.md).
Seven focused tests pass, including modular pointer update equivalence and ordered byte reads/registers/NZCV on both preprocessing paths.

Predecessor 2e673d3b09 B refused at B93280 / P0x1b70, processed 4451218, jump sequence 65537, direct frame 464 B, rounded chain 480 B. The endpoint is min(X10,100). Its observed X9 map pointer advances independently at P0x1b64. Retained comparisons: atetframe322 B94606 / P0x1b70 / 4552149 processed / 65537 jumps; c0fa419b47 B94623 / P0x1b70 / 4715861 processed / 65537 jumps. Each B keeps its verdict. No predecessor claim or load was repeated.

State: generation running; comparison and first-load pipeline active

Named counts before -> after: BCC 0/0 -> 0/0; Cilium 0/0 -> 0/0; Katran 0/0 -> 0/0; OTel 0/0 -> 0/0; Tetragon 0/1 -> 0/1; Tracee 0/0 -> 0/0. Application-wide counts come from the coordinator census.
Exact next step: Read completion.done and completion-state.json; if incomplete, read generate.rc and completion.log and resume only the first incomplete stage. Do not repeat a claim or load.
Jobs: generate PID 1669046; completion PID 1670344. Generation started 2026-12-07 near 14:50Z, expected near 15:01Z. Pipeline deadline near 15:25Z. Raw output: /workspaces/kprog-raw/atetframe338/. Spark directory: /home/yunwei37/kprog-verify/atetframe338. Transfer: {"ip": "10.42.1.20", "port": 59915}.
The completion driver records frames, compares with the atetframe336 B, claims only different B, loads each reserved B once in a 16 GiB Spark guest, records the indexed verdict and instruction mapping, then lands on acceptance or saves and drops on refusal. A frame chain above 512 B stays unloaded. Read completion-state.json and completion.done before continuing; resume only the first incomplete stage.
