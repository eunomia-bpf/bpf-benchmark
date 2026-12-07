atetframe349: post-BZEDvA packed tag bit selection.

State: new candidate refused; first verdict indexed; candidate saved and worktree removed.

Retained candidate bf1bb7de70 was refused at B68513/P0x1974 after 16777217 processed instructions, direct frame 488 B and rounded chain 512 B. The native instruction is LDP X30, X25, [SP,#16]. B68513 tests R2==0; the retained trace has R2=4 after masking the selected nibble position. B68511 copies R4 to R3 and B68512 shifts R3 by four. This is a conditional selection of a packed tag nibble. This instruction is the processing-limit endpoint; its retained trace does not establish its fraction of total state growth. The earlier f48d41c661 B remains refused at B94770/P0x1b70 after 4584887 processed instructions and 65537 jumps, with a 480 B rounded chain. Every verdict stays with its B.

Production candidate 0a6b92a808: Keep packed tag bit selection as full-width scalar arithmetic. Restore the saved candidate chain while preserving current master changes. Retain the exact XOR/AND/XOR expression through target instruction selection with early-clobber register constraints. All native values, tag nibbles, reads and writes, exits and NZCV are preserved. The commit follows the faithful specialized interpreter sentence in kprog/docs/design.md.

Focused test passed: packed reads and writes at capacities 32,64,128,256,512,1024 bytes; emitted target selector evaluated over 343 full-width operand combinations. The same test checks target fixed shifts. Generation names only post-BZEDvA, uses the task worktree gen.py, CPUs 8-19 and a generation-only 6 GiB limit. Loads use a 16 GiB Spark guest outside that limit.

Candidate decision: {"state": "reserved", "comparison": "different: btf rel .relkprobe/trusted sec kprobe/trusted", "claim_exit": 1, "frame": {"functions": [{"name": "trusted_arm64_arm64_sim_xdp", "frame": 488, "rounded": 512}], "rounded_call_chain": 512}}.
New B: refused; first refusal B83381/P0x196c; processed 16777217; jumps None; frame 488 B; rounded chain 512 B.

Named counts before -> after: Tetragon 0/1 -> 0/1; BCC, Cilium, Katran, OTel, Tracee each 0/0 -> 0/0. Application totals belong to the coordinator census.

Background PIDs: {"next-completion": "1771439"}. Generation began around 16:39Z; expected generation completion around 16:50Z and first-load completion around 16:55Z. Raw generation: /workspaces/kprog-raw/atetframe349/gen. Pipeline state: completion-state.json; done marker: next-completion.done.

Next: Read next-instruction-evidence.json and next-decision.json. Continue from the newly measured instruction with native semantics and NZCV kept, and a rounded chain at most 512 B. The new candidate commits are saved under worktrees-saved; issue no repeat load.

Blockers: none recorded; pending operations and their exact next step are above.
