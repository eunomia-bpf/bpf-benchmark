# Arm64 singleton verdict and native mapping

The post-Z9ztjU B generated at candidate f1be1054c4bb54c0484c721a1488d668dca11614 is refused at B3465, processed 1,688 instructions, stack 248 bytes. The prior asweep2 B remains recorded as refused at B3307, processed 1,337 instructions, stack 280 bytes. Both refusals report pointer addition by 4294967168 (0xffffff80). B3465 maps through BTF C line 6323 to native execve_send+0x7c8, object address 0x15f8: adds x2,x23,x25. The native W subtraction/select sequence defining x25 remains the next lowering site to investigate. Z9ztjU-evidence.json records the new mapping beside the predecessor's evidence.

The predecessor relay request sweeprest1-1 returned exit 2 before dispatch (“missing or unknown host line”). The replacement request sweeprest2-1 used the required spark2 host line and returned exit 0, remote PID 1984734. Its first-load archive was extracted once into /workspaces/kprog-raw/sweeprest2/verdicts-sweeprest1-first, summarized with vlog, and added to vindex under the existing sweeprest1 claim. No new claim or second load occurred. The uploaded log and request JSON are retained in this receipt. The load used verification source a8a175f07dfddceb184ddb70209e77c37ac75ac2 and the unchanged standard checker in a sixteen-GiB arm64 KVM guest. Transfer server PID 1817165 was stopped after successful upload. The candidate remains saved and unlanded; its generated frame is 304 bytes and rounded call chain 320 bytes.

The refreshed index contains three later Tracee acceptances: post-t69qvy (acopygap1), post-XNsb6b (acmpfix1-twins), and post-zxouP5 (arodata1d). These retained verdicts account for the count change below. This session adds zero acceptances.

| Application | Cohort | Predecessor accepted | Current retained accepted |
| --- | ---: | ---: | ---: |
| Tracee | 11 | 8 | 11 |
| Tetragon | 4 | 0 | 0 |

Before refreshing the index, a post-zxouP5 generation was started and stopped when its retained acceptance was discovered. It produced no completed generation, comparison, claim or load. stopped-generation.json names its stopped process tree, PIDs 1950619, 1950620, 1950669 and 1950824. Intermediate scratch was removed after stopping. No other retained accepted request was generated, compared or loaded. The earlier post-zxouP5 mapping remains an inspection record beside its later acceptance.

The next remaining request is post-vSeBHs. Its latest indexed B belongs to amemset1d and was generated from f2ededd7cfbbb8ef96664905f96da35873d06afa. vlog reports refused at B54479, processed 16,777,217 instructions, stack 464 bytes. Its BTF line maps uniquely to native event_execve+0x1590, object address 0x3550: ldr x24,[sp,#168]. The neighboring native operations update message flags and restore a pointer before loading its counter. The processing limit occurs at an ordinary stack reload; this retained log does not measure which earlier region dominates the state count. No lowering change is established by that instruction alone. vSeBHs-evidence.json and vSeBHs-native.json retain the mapping. No new B or load was made for this request.

The task worktree was created at 600a4f309a and dropped unchanged at 19:43:55Z. No production commit or landing occurred. No performance or paper work occurred. All task jobs have ended, and no relay or transfer blocker remains.

## Exact next step

For post-Z9ztjU, continue from the indexed f1be1054c4 refusal and native execve_send+0x7c8. Inspect why the unsigned W SUBS/CSEL value still reaches the addition as 0xffffff80, keeping the native W zero extension, NZCV semantics and access order. Make a faithful lowering change in a fresh task worktree, generate only this still-refused request, compare against the retained candidate B, and claim/load only a different B once. The retained B has its verdict and is never loaded again. The candidate is preserved at /workspaces/kprog-raw/worktrees-saved/kprog-sweeprest1-20261207T171907Z/ and by commit f1be1054c4.

For post-vSeBHs, consult continuing amemset receipts and the refreshed index. If it still lacks acceptance, use the documented arm64 processing-limit diagnostic once for the latest retained B to identify the measured native region before changing its lowering. post-fSeJSO remains with arange/memory lowering work, and post-JJoagQ with atetframe. Remaining named cohort: post-vSeBHs, post-Z9ztjU, post-fSeJSO and post-JJoagQ.
