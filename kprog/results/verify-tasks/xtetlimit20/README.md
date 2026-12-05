# Unsigned grouped-fill interval preservation

Candidate ca7f19a68c preserves the native fill iterator with empty identity assembly so the existing unsigned comparison remains through loop unrolling. It follows design.md step 2: specialize the faithful interpreter to P and submit B to the stock checker. The earlier condition-byte and induction candidates remain in 3623a83ae6 and 04965e396c.

The native postfix comparisons at P 0x12a4 and 0x154d leave counts 0..127 on the paths reaching P 0x1a36. Destination offset 4 gives maximum written offset 130 in the 132-byte value. interval-evidence.md and fill-instruction-evidence.json retain the branch and map evidence. The shared call also serves prefix paths with count 0..255 in a 16384-byte heap.

513 count cases checked exact filled bytes and untouched sentinels. The BPF unit comparison retained unsigned range tests across the unrolled body. One generation succeeded, bsame reported different, the vindex claim returned reserved, and one stock-checker load recorded refused at B65412 after 16777217 processed instructions, frame 496 B. The verdict was indexed and read back. The prior B keeps its own verdict. Verification source hashes and the exact generation commit are retained in verification-tool.json.

Tetragon named retained accepted requests: 0/14 before, 0/14 after. Application-wide counts remain with the coordinator census. The other thirteen requests retain their prior verdicts. No production change landed; the candidate and prior commits were saved and the worktree removed. result.md names the retained object and exact next diagnostic. No background job remains. Raw logs and objects remain in /workspaces/kprog-raw/xtetlimit20/.
