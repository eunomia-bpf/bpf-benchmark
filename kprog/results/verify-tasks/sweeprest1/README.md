# Arm64 singleton inventory and SUBS carry lowering

The inventory covers the fifteen refused or layout-exceeded requests in asweep2 and asweep3. All fifteen current B/context pairs return retained verdicts from vindex lookup; post-JJoagQ now has an indexed refusal from atetframe350. Eight requests have retained acceptances and received no generation, comparison or load. Seven requests remain without a retained acceptance. Counts describe this named cohort; the coordinator census owns application totals.

| Application | Cohort | Accepted before | Accepted after | Remaining before | Remaining after |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tracee | 11 | 8 | 8 | 3 | 3 |
| Tetragon | 4 | 0 | 0 | 4 | 4 |

Inventory order first encounters post-t69qvy, recently covered by amapidx1-sweep, and post-vSeBHs, with a new indexed observation by atetprobe1 at 17:03:57Z. The selected request is post-Z9ztjU, whose latest retained refusal is asweep2. The index observation is a durable task record even where a README is still absent. inventory.tsv records the newest committed README, retained index task and time, initial refusal summary, retained BTF instruction, and native instruction candidates. Multiple native candidates are recorded explicitly when a retained BTF helper expansion identifies several call sites.

For post-Z9ztjU the first refusal is B3307: the map-value pointer addition has an offset of 4294967168 (0xffffff80). The BTF record maps this to native execve_send+0x7c8, object address 0x15f8: adds x2, x23, x25. The defining sequence at native addresses 0x14f8 through 0x1504 is subs w8,w24,#0x7f; mov w9,#0x7f; csel w22,w24,w9,lo; csel w25,wzr,w8,lo. In particular, the native W result is zero extended; it is not reinterpreted as a signed offset.

Candidate f1be1054c4bb54c0484c721a1488d668dca11614 adds 46 production lines and one freeze-open evidence row. The lowering exposes the unchanged unsigned SUBS carry comparison to each W CSEL, including consecutive selects, using the original input and the exact truncated subtraction result. The original SUBS computes NZCV; the selects leave NZCV unchanged. Register writes, native access order and all outcomes remain intact. The design sentence is “I 不插任何检查、逐条忠实翻译”.

The generated-C fixture compiles and executes nine boundary inputs for each of lo, hs, cc and cs. All 36 cases report zero mismatches. Generation of post-Z9ztjU completed at this candidate. bsame prints “different: rel .reltracepoint/trusted/trusted sec tracepoint/trusted/trusted”. The sole function has a 304-byte frame, rounded to a 320-byte chain. vindex claim returned 1 (reserved). No load has occurred in this session as of this receipt snapshot.

The first-load package is sweeprest1-20261207T1716Z-input.tar.gz; its identity manifest names the generation source, verification source and every packaged file hash. A sixteen-GiB arm64 KVM guest is queued on spark2 through spark-relay/req/sweeprest1-1.sh. The relay has not yet returned a remote PID. The transfer server PID is 1817165, with port recorded in server.port and address read from hostname -I (10.42.1.20). The generation process 1815470 has exited successfully; the inventory process 1815715 has exited successfully. No performance or paper work occurred.

The candidate was saved and its worktree removed at 17:19:07Z. The preserved patch is /workspaces/kprog-raw/worktrees-saved/kprog-sweeprest1-20261207T171907Z/0001-Preserve-unsigned-SUBS-carry-in-arm64-conditional-se.patch; the commit object also remains available.

## Exact next step

Read spark-relay/res/sweeprest1-1.out and .rc when the relay services the request. The remote job runs under /home/yunwei37/kprog-verify/sweeprest1-20261207T1716Z; its load.log records the runner and its guest log. Expected result: /workspaces/kprog-raw/sweeprest1/sweeprest1-20261207T1716Z-result.tar.gz, normally within five minutes after dispatch. No finish time is available while the relay request remains queued.

Extract that archive to a fresh verdict directory, summarize the request log with coordinator/tools/vlog.py, and add that actual first verdict using vindex.py add with gen/arm64_qemu_corpus_19700101_000003_665543-post-Z9ztjU/trusted_arm64.bpf.o, context.json and task sweeprest1. The reservation is already held: do not claim or load it again. Restore the saved candidate into a new wt.sh task worktree from its committed diff only if required to land an acceptance; commit plainly and run wt.sh land. If refused, retain its B, commit and verdict, record the new first instruction and native mapping, and continue from that measured cause. If the relay failed before the checker started, continue this same reserved first load. Stop transfer server 1817165 after successful upload. Remaining requests: post-t69qvy, post-vSeBHs, post-Z9ztjU, post-fSeJSO, post-JJoagQ, post-XNsb6b, post-zxouP5. Recent tasks own the other six; the next bounded continuation handles this candidate's first verdict.
