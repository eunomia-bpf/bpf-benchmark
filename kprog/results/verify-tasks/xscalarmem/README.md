# x86 memory-operand pointer provenance

The candidate retains typed pointer representatives for 64-bit memory-source ADD/SUB and immediate ADD/SUB to an RSP slot. Architectural memory reads, writes and arithmetic flag calculations retain their existing operations. The source change is 24 additions and one deletion in kprog/x86/x86_sim_local_bpf.h. No test fixture is added to the production tree.

Generation base: 0a8a2de82dd8a611dbafece6fdddde0a53c17592. The exact uncommitted source delta is source.patch; gen.json files bind each B to that base and delta. The candidate commit f84b521a0c141842f4d6dadc5110943acac3c07a landed through wt.sh as 3cd327fa37a00bc5d4f107cba5277c7b3d8c98b3. The landed header hash equals the tested header hash. kprog/verify source used by the loads: 2bd897813666ac8b475ef08c9d874681cc8c03e8. Raw output: /workspaces/kprog-raw/xscalarmem/.

| Application, named requests | Before accepted | Candidate accepted |
|---|---:|---:|
| Tracee | 0/5 | 1/5 |
| OTel | 0/1 | 0/1 |
| Tetragon | 0/1 | 0/1 |

post-iXPAA7 is accepted. At P0xbbd and subsequent loop copies, ADD reads the map pointer saved at rsp+8. The old ALU_MEM handler wrote a numeric result and cleared its tag; the resulting scalar reached the memset at P0x869 (old B1765). The candidate retains the saved map pointer and adds the original masked scalar offset.

The candidate moves post-E1L3Uy, post-JnbpzZ and post-Ud1RYD beyond their earlier scalar accesses. Their remaining refusals are B43761, B25398 and B133877: a bufs map-value pointer is added to the .bss.kprog_stack arena pointer. The respective source locations precede linked P0x2d56, P0x2c0c and P0x2330 string reads. These remain compiler representation questions.

For post-2kO4j3, P0x21be adds 0x4c in place to a saved pointer. Its representative now survives that write. The candidate is refused at B11875 in the memset corresponding to P0x1727: a one-byte store at offset 280 in a 280-byte private arena. The recorded state has base offset 50 and scalar index 230. The byte write and refusal are retained; the relation between this bound and P remains open.

post-p6cqdZ keeps its retained refusal at B437. P0x329 reads ctx[0], which the checker types as scalar, and P0x32c dereferences that value plus 0xa0. The arithmetic change produces the same B. post-HqyBGr also produces the same B and keeps B1464 refused: this is the exceptional-outcome arm of P0x820, DIV r12d, with narrowed divisor zero in the recorded state. It is not an erased dereference pointer. Neither identical B was loaded again.

All P PCs above refer to the linked proof object. programs.tsv names each original request, B, context and log; diagnosis.json retains bounded register/branch excerpts and both verdicts. Each earlier verdict stays associated with its original B. The initial current-source pass loaded seven changed B once each, the RMW pass loaded one changed B once, and the final typed pass loaded five changed B once; the two identical objects reused their retained verdicts. The shared verdict index was claimed before each first load and updated afterward.

alu-check.c and alu-check.log record nine host checks of arithmetic bytes, widths and pointer provenance for both affected handlers. The generated B receives the ordinary per-program verifier load. No timing runs occurred.

## Accepted-program checks and delivery

The 73 accepted controls selected from the fixed census each contain memory-source 64-bit ADD/SUB or immediate ADD/SUB to an RSP slot. All 73 generated successfully. bsame.py comparisons are retained in controls-results.tsv. The shared index yielded six retained acceptances, including five same-batch cross-request aliases; 67 distinct new B/context keys were loaded once and accepted. Accepted-program losses: zero. The selected 80-program result is:

| Application | Accepted before | Accepted candidate |
|---|---:|---:|
| BCC | 2/2 | 2/2 |
| Cilium | 21/21 | 21/21 |
| Katran | 1/1 | 1/1 |
| OTel | 6/7 | 6/7 |
| Tetragon | 0/1 | 0/1 |
| Tracee | 43/48 | 44/48 |
| Total | 73/80 | 74/80 |

These are the named requests plus affected accepted controls; full application counts remain with the coordinator census. The production change was pushed by wt.sh, and the worktree was removed. No generation or load remains running.

## Next step

Trace the private-arena address materialization reached with a bufs map-value pointer in post-E1L3Uy, post-JnbpzZ and post-Ud1RYD. Start with diagnosis.json, the final typed B and logs named in programs.tsv, and X86_SIM_L_STACK_MATERIALIZE, X86_SIM_L_READ_REG_PTR_INTO and the tagged-load/stack-alias operations in kprog/x86/x86_sim_local_bpf.h. Their linked P read PCs are 0x2d56, 0x2c0c and 0x2330. Preserve each earlier verdict and load only a changed B once. The post-2kO4j3 private-arena bound and the two retained identical refusals remain separately recorded above.
