# Arm64 singleton continuation

The predecessor relay returned exit 2 with “missing or unknown host line” for sweeprest1-1. The request did not dispatch, and its expected result archive is absent. This session queued sweeprest2-1.sh with the required first line `# host: spark2` to continue the existing reserved first load. No new claim or load was made. At this receipt the replacement request remains in spark-relay/req, with no remote PID or relay result.

The reserved B is post-Z9ztjU generated at candidate f1be1054c4bb54c0484c721a1488d668dca11614. Its verification source is a8a175f07dfddceb184ddb70209e77c37ac75ac2. Its frame is 304 bytes and rounded chain 320 bytes; the preceding bsame result is different. The existing transfer server PID 1817165 remains active at 10.42.1.20:43901. The candidate stays saved, with no production landing in this session.

The refreshed shared index contains three subsequent Tracee acceptances: post-t69qvy (acopygap1), post-XNsb6b (acmpfix1-twins), and post-zxouP5 (arodata1d). These retained verdicts account for the count change below; this session adds zero acceptances. Before that refresh, a post-zxouP5 generation was started and then stopped when its retained acceptance was discovered. The stopped process tree is recorded in stopped-generation.json; it produced no completed generation, comparison, claim or load. The exact stopped PIDs were 1950619, 1950620, 1950669 and 1950824. Its intermediate scratch was removed after stopping. No other retained accepted request was generated, compared or loaded.

| Application | Cohort | Predecessor accepted | Current retained accepted |
| --- | ---: | ---: | ---: |
| Tracee | 11 | 8 | 11 |
| Tetragon | 4 | 0 | 0 |

The remaining requests are post-vSeBHs, post-Z9ztjU, post-fSeJSO and post-JJoagQ. The latest indexed post-vSeBHs B belongs to amemset1d and was generated from f2ededd7cfbbb8ef96664905f96da35873d06afa. vlog reports refused at B54479, processed 16,777,217 instructions, stack 464 bytes. Its BTF line maps uniquely to native event_execve+0x1590, object address 0x3550: ldr x24,[sp,#168]. The neighboring native operations update the message flags and then restore the pointer before loading its counter. This is an ordinary stack reload at the processing limit; the retained log does not measure which earlier region dominates the state count. No lowering change is justified by this instruction alone. vSeBHs-evidence.json and vSeBHs-native.json retain the B/source mapping. The earlier post-zxouP5 mapping is also retained as an inspection record beside its later acceptance.

The sweeprest2 task worktree was created at 600a4f309a and dropped unchanged at 19:43:55Z. No production commit was made. No performance or paper work occurred.

## Exact next step

Process spark-relay/res/sweeprest2-1.out and .rc. If dispatch succeeds, the remote runner is /home/yunwei37/kprog-verify/sweeprest1-20261207T1716Z/load.py; its load.log and guest log identify the run. Expected upload: /workspaces/kprog-raw/sweeprest1/sweeprest1-20261207T1716Z-result.tar.gz, normally within five minutes of dispatch. The remote PID and finish time remain unknown before dispatch. Extract the archive once into a fresh verdict directory, summarize its request log with coordinator/tools/vlog.py, and add the verdict with vindex.py add under the existing sweeprest1 claim using /workspaces/kprog-raw/sweeprest1/gen/arm64_qemu_corpus_19700101_000003_665543-post-Z9ztjU/trusted_arm64.bpf.o and /workspaces/kprog-raw/sweeprest1/context.json. Do not claim or load this B again. Stop server 1817165 after successful upload.

On acceptance, restore candidate f1be1054c4 in a fresh task worktree on current master, refresh the freeze-open evidence row, commit plainly and land it. On refusal, record the new first instruction and native mapping next to the prior B3307 refusal. For post-vSeBHs, first consult the continuing amemset receipts and refreshed index; if it still lacks acceptance, the next independent diagnostic is one processing-limit state capture for its latest retained B, using the documented arm64 diagnostic path, to identify the measured native region before changing the lowering. post-fSeJSO remains with the arange/memory lowering work, and post-JJoagQ with atetframe. The external blocker is relay dispatch; this session ends with the exact continuation recorded.
