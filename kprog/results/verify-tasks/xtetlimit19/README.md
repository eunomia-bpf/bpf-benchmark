# Fixed-stride induction lowering

Tetragon named retained accepted requests: 0/14 before, 0/14 after. Application-wide counts remain with the coordinator census. One shared B was generated and loaded once. The other thirteen requests retain their earlier verdicts.

Candidate commits, saved without landing:
- d895294a60 Keep condition-byte combinations in scalar register dataflow (restores 45871bf98d; 45 production lines changed).
- 0878c3ceec Preserve fixed-stride induction relations at native loop exits (114 production lines added, one freeze-open row).

The induction matcher identifies P 0x1d3b and exposes rbx >= rcx while retaining the source CMP and every architectural flag. It derives an invariant aligned positive bound from a zero-extended native word, zero initialization, a single fixed-stride counter update and unchanged saved bound. Nine changed induction, bound, restore and entry cases are declined. Comparisons over 4096 counts and strides 1,2,4,8 passed, together with Python compilation and git diff --check. matcher-check.json preserves those checks.

The completed generation returned zero. bsame against the retained xtetlimit17 B reported different. vindex claim returned reserved; one stock-checker load recorded refused at B85425, processed 5514396, frame 496 B. vindex add stored the refusal; read-only lookup retains it. B at 45871bf98d remains refused at its recorded B48390 verdict; B at 0878c3ceec has its separate B85425 verdict. No verdict is replaced.

The first refusal maps through DWARF to generated line 5219, P 0x1a36, the native memset call. The checker reaches a byte store at map-value offset 132 with value_size=132. Its grouped-fill index reaches 128 while the preceding equality compares against a scalar bounded by 111; the destination base is offset 4. instruction-evidence.txt preserves the exact instruction records. memset-source-instructions.txt records the source call and register setup. The existing x86_loop_length_bound returns None for RDX at this call, so x86_bounded_fill_calls does not select it. These facts identify the next lowering problem; no source semantic defect is established by this receipt.

Generation and verification source: candidate 0878c3ceec on base 4ebb9d0081. verification-tool.json records the actual file hashes; run_guest.sh, verify_guest.py and gen.py match the shared checkout at receipt time. Context, claim, add, lookup, object and compressed checker log are retained. The task's prior pipeline completed; processes.txt is its historical snapshot. No background job remains.

Candidate patches and commits: /workspaces/kprog-raw/worktrees-saved/kprog-xtetlimit19-20261205T202234Z/. The task worktree was removed after its no-gain verdict. Compiler scratch was removed after evidence extraction. Raw results, object and logs remain under /workspaces/kprog-raw/xtetlimit19/.

Exact next step: restore the saved candidate in the next authorized task. Trace RDX from RBX into P 0x1a36 and preserve the native memset count interval through its grouped byte-fill lowering. Start with x86_loop_length_bound and x86_bounded_fill_calls in kprog/verifier_shaping.py and the X86_OP_CALL_MEMSET_REG lowering. Establish the source interval before changing the lowering; preserve native values and introduce no runtime refusal. Generate the named shared B, compare against this receipt's object using bsame, claim and load only a different unindexed B once, and land on named gains. Benchmark settings, performance and paper files stay as recorded.
