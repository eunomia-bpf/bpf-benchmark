Arm64 linear packet end representation

Candidate a6606c2c8b — Preserve linear packet end identity in arm64 lowering. Production: 23 added lines, 2 removed lines in verifier_shaping.py and freeze-open.tsv; candidate is saved, with no production landing yet. Generation and verification source: a6606c2c8b. The shared source remains unchanged by this candidate.

post-m1Ugyx at 7f1174e557 was refused at B643 after 1,478 processed instructions, with stack depth 200. B643 reads one byte at packet offset 23. It maps to P0xd4 (ldrb w9, [x24, #9]). P0x48 loads skb data, P0x4c loads paired len/data_len, P0x50 subtracts those 32-bit lengths, P0x58 adds the head length to data, and P0x60/P0x64 compare and branch. B186 compares packet+34 with packet+scalar headlen; that expression carries no data_end identity and proves no packet range.

The candidate represents this exact native data+(len-data_len) expression with the equivalent skb data_end ABI pointer. It preserves the native bounds branch. Calls, packet-shape stores, clobbers and truncated data-pointer copies prevent recognition. The complete retained native entry recognizes exactly P0x58. Seven focused cases pass; check.py and unit.json record them. This follows design.md's faithful interpreter and pure translation sentence.

Generation completed successfully in 98.210 seconds, peak child RSS 2,545,440 KiB, under the 6,291,456 KiB address-space bound. bsame.py records different B. The generated B has one data_end context read; its maximum frame-relative offset is 256 bytes. No new guest verdict is recorded yet. The shared index claim returned 1 (reserved) and permits this B's first load. The driver stopped once before claiming because request serialization omitted trailing empty fields; corrected serialization retains all nine fields and generation was not repeated.

The Spark relay request aframe172-001.sh is queued. It starts a detached worker on spark1, using a 16 GiB KVM guest outside the generation bound. The worker loads only post-m1Ugyx once; the driver collects its output and adds the verdict to the index. Raw input archive, context, canonical comparison and request identities are under /workspaces/kprog-raw/aframe172. Previous verdicts remain attached to their original B. post-zI4Shd is outside this step and is not regenerated or loaded.

Accepted / manifest totals, aframe168 fixed baseline carried forward; this pending candidate adds no acceptance:

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Next step: collect /workspaces/kprog-raw/aframe172/results/aframe172-000/ and records.json after driver.done. The queued relay has no completion-time estimate; after it starts, the one-program guest load is expected within several minutes. Driver PID 61414 and transfer-server PID 59944 remain active; generation PID 58651 and cleanup PID 61227 completed. Worker PID will be in spark-relay/res/aframe172-001.out and on Spark at /home/yunwei37/kprog-verify/aframe172-load2/worker.pid. Output archive: aframe172-000-result.tar.gz. The worker has an 1,800-second runtime bound from launch. Do not claim or load the reserved B again; let this existing pipeline finish its first load.

On acceptance, create a fresh wt.sh task worktree, restore a6606c2c8b, and land using wt.sh land; the B and indexed verdict already belong to that candidate and need no regeneration or reload. On refusal, summarize the new first instruction and processing count, record the verdict with a6606c2c8b, and continue from that instruction in a new bounded task. Candidate and patch are saved under /workspaces/kprog-raw/worktrees-saved/kprog-aframe172-20261206T102921Z. The aframe172 worktree was removed after generation and packaging.

Blocker: the Spark relay has not executed the queued request at this snapshot. No timing or paper work ran.
