# Saved map-key provenance and loop interval

Application: x86 Tetragon, fourteen named requests sharing post-13aOPX B. Retained accepted counts before: 0/14; after: 0/14. No census ran. This session generated zero B and performed zero loads. No production change landed.

Restored 45871bf98d as candidate 7b060aa2a3 at base a0456a18a0. Its predecessor B remains indexed refused: B48390, processed 1065527, frame 496 B, verification source c65d03ba6587a59916d4e33853e8757c12664b10. Read-only vindex lookup confirmed task xtetlimit17 and verdict refused. The candidate was saved and the worktree removed.

P 0x16bc forms the key address as r15+16, P 0x16c0 saves it at rsp+216, and P 0x1d83 reloads it. A retained successful visit to the same B call has a process_call_he map-value key pointer at offset 24352; the key is a map-backed address saved on the native stack.

On the retained refusal path, P 0x1d30 writes a 32-bit result at rsp+rbx+64. At B49434-B49436, rbx=152 gives stack-cell index (152+64)/8=27. B50099 clears the corresponding tag nibble and B50100 clears its saved pointer. B40839 writes value 1 at offset 216 in the native-stack representation. P 0x1d83 then reads scalar bytes; B48380 passes that scalar as R2 and B48390 is refused. This identifies the provenance loss before the key reload: indexed result storage reaches the saved pointer slot.

The source loop setup at P 0x1650-0x16d5 clamps the nonzero count to 1..4 and computes a byte bound in {4,8,12,16}. P 0x16dd starts rbx at zero; P 0x1d34 increments it by four and P 0x1d38-0x1d3b exits on equality. P 0x16fc retains the bound in r13. A source-CFG traversal from 0x16ff through the loop contains 254 instructions, no write to r13, and one external exit, 0x2137. The four effective counts have last result offsets 64,68,72,76, below key slot 216. The retained checker path instead reaches rbx=152 and subsequently compares the incremented 156 with bound 8 at B40842-B40843. These observations identify a lost induction/equality relation. They do not establish a source-level semantic error.

The pointer metadata invalidation at the observed overlapping write is consistent with the represented memory write. Reconstituting the earlier pointer at the helper would discard that write. The next change belongs to preserving the measured loop interval during lowering, with a proof of equivalence for the zero-based step-four induction and its fixed positive multiple-of-four bound. Source P, checker and execution path remain unchanged.

Evidence: instruction-evidence.txt, source-instructions.txt, tagword-evidence.json, loop-cfg.json and summary.json. Raw retained object and compressed checker log remain under /workspaces/kprog-raw/xtetlimit17/setcc-candidate/. This session artifacts and read-only index lookup are under /workspaces/kprog-raw/xtetlimit18/. Saved candidate: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit18-20261205T195838Z/. No background job remains.
