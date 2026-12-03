## atetcopy18

The inherited atetcopy17 worktree contains continuation16's historical
7781c68d58 composition plus candidate12, the static-linkage correction,
and ab681a116d's map-value pointer identity line in READ_FAULT_INTO.
The retained patches identify the full combination against 7781c68d58
and the inherited worktree HEAD, 5f88d3ad117d2edd2b3a98173003dded6004c95c.

One newly generated post-3zovZd B is loaded once. The stock checker refuses
B5794: `R1 bitwise operator ^= on pointer prohibited`; processed 18,004
instructions, stack depth 464. B5787 bounds a scalar to 0..16383.
B5788 obtains the map-value pointer with fixed offset 144; B5789 adds
that scalar. B5793 copies the pointer into R1; B5794 XORs it with -1,
then B5795 shifts right 63. The disassembly associates B5790..B5798 with
generated C line 2346 and shows branches B5800 and B5801 after the sign
extraction. The final 52 verifier-log lines retain the preceding branches
and register states. The pointer identity line leaves this refusal in
the generated B. Classification remains an unresolved compiler/type
investigation; this step assigns no P-side classification.

| Application / scope | Before | This step |
| --- | --- | --- |
| Tetragon, named cohort | baseline: 0 accepted / 16 refused | 0 accepted / 1 refused / 15 not loaded |
| Tetragon, post-3zovZd | continuation16: refused B3996, processed 15896 | refused B5794, processed 18004 |

Each run retains its own result. Master application and all-program totals
remain the coordinator census's responsibility. Production changes landed:
0 lines. Verification-tool commit: 7af777daa2130dff6b77289e410a0e3e1cdbb473.
A separate 2-vCPU, 2-GiB Spark1 KVM guest runs kernel 7.0.0-rc2+ and powers
down after the load. All five recorded source-hash checks pass. The copied
host status-polling path was corrected by materializing the completed
status at its expected host path; the guest performed one program load.

P proof SHA-256: 036a4d7f10fec9af354797f2daf68c7847db5f3171723b63cb532a9a812f8c06.
B SHA-256: 56850fbb1f5259c4cca89b5eba6dc3bc1e0f4bb1bc54a2e944a436b8907026d9.
Raw output: /workspaces/kprog-raw/atetcopy17/.
The worktree draft is saved at
/workspaces/kprog-raw/worktrees-saved/kprog-atetcopy17-20261203T062257Z;
the worktree is removed through wt.sh.

Next: reconstruct the three historical generator files from 7781c68d58
and apply continuation18-candidate-relative-7781.patch in a fresh task
worktree. Trace generated C line 2346 and B5794's sign extraction to the
native instruction and its interpreter macro before making another
candidate. Start from continuation18-{candidate-relative-7781.patch,
artifacts.json,refusal-context.txt,refusal-disassembly.txt} and
continuation16-prepare.py. Preserve native semantics and the stock checker's
pointer rules. If the operation is required by P and cannot be represented
under those rules, record the native instruction evidence and retain the
refusal. Otherwise carry the original type through that translation and
load only newly generated B. Cover all sixteen named requests before
landing production changes. This session ends at one completed candidate
and load. No external blocker remains.
