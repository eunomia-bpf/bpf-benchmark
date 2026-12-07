atetframe349: post-BZEDvA packed tag bit selection.

State: production candidate committed; generation running.

Retained candidate bf1bb7de70 was refused at B68513/P0x1974 after 16777217 processed instructions, direct frame 488 B and rounded chain 512 B. The native instruction is LDP X30, X25, [SP,#16]. B68513 tests R2==0; the retained trace has R2=4 after masking the selected nibble position. B68511 copies R4 to R3 and B68512 shifts R3 by four. This is a conditional selection of a packed tag nibble. This instruction is the processing-limit endpoint; its retained trace does not establish its fraction of total state growth. The earlier f48d41c661 B remains refused at B94770/P0x1b70 after 4584887 processed instructions and 65537 jumps, with a 480 B rounded chain. Every verdict stays with its B.

Production candidate 0a6b92a808: Keep packed tag bit selection as full-width scalar arithmetic. Restore the saved candidate chain while preserving current master changes. Retain the exact XOR/AND/XOR expression through target instruction selection with early-clobber register constraints. All native values, tag nibbles, reads and writes, exits and NZCV are preserved. The commit follows the faithful specialized interpreter sentence in kprog/docs/design.md.

Focused test passed: packed reads and writes at capacities 32,64,128,256,512,1024 bytes; emitted target selector evaluated over 343 full-width operand combinations. The same test checks target fixed shifts. Generation names only post-BZEDvA, uses the task worktree gen.py, CPUs 8-19 and a generation-only 6 GiB limit. Loads use a 16 GiB Spark guest outside that limit.


Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census.

Background PIDs: {"generate": "1769767", "next-completion": "1771439"}. Generation began around 16:39Z; expected generation completion around 16:50Z and first-load completion around 16:55Z. Raw generation: /workspaces/kprog-raw/atetframe349/gen. Pipeline state: completion-state.json; done marker: next-completion.done.

Next: Read next-completion.done and completion-state.json once the existing pipeline exits. It records frames, compares with bsame by its printed word, reuses retained verdicts, and loads only a reserved changed B once. It lands an accepted candidate or saves and removes a refused worktree. On refusal continue from next-instruction-evidence.json and next-decision.json; issue no repeated claim or load. If next-error.txt exists, resume only the incomplete step.

Blockers: none recorded; pending operations and their exact next step are above.
