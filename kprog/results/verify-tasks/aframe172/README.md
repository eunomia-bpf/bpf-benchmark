Arm64 linear packet end representation

Candidate a6606c2c8b — Preserve linear packet end identity in arm64 lowering. Production: 23 added lines, 2 removed lines in verifier_shaping.py and freeze-open.tsv; candidate is saved, with no production landing yet. Generation and verification source: a6606c2c8b. The shared source remains unchanged by this candidate.

post-m1Ugyx at 7f1174e557 was refused at B643 after 1,478 processed instructions, with stack depth 200. B643 reads one byte at packet offset 23. It maps to P0xd4 (ldrb w9, [x24, #9]). P0x48 loads skb data, P0x4c loads paired len/data_len, P0x50 subtracts those 32-bit lengths, P0x58 adds the head length to data, and P0x60/P0x64 compare and branch. B186 compares packet+34 with packet+scalar headlen; that expression carries no data_end identity and proves no packet range.

The candidate represents this exact native data+(len-data_len) expression with the equivalent skb data_end ABI pointer. It preserves the native bounds branch. Calls, packet-shape stores, clobbers and truncated data-pointer copies prevent recognition. The complete retained native entry recognizes exactly P0x58. Seven focused cases pass; check.py and unit.json record them. This follows design.md's faithful interpreter and pure translation sentence.

Generation completed successfully in 98.210 seconds, peak child RSS 2,545,440 KiB, under the 6,291,456 KiB address-space bound. bsame.py records different B. The generated B has one data_end context read; its maximum frame-relative offset is 256 bytes. The first guest load refused B at a6606c2c8b at B7208 after 4,415 processed instructions: R2 invalid mem access 'scalar', stack depth 248. The old B643 packet-range refusal is absent on this path. The shared index claim returned 1 (reserved), and the completed single load was added durably to the index. The driver stopped once before claiming because request serialization omitted trailing empty fields; corrected serialization retains all nine fields and generation was not repeated.

The Spark relay executed aframe172-001.sh on spark1. Its detached worker PID 1913166 used a 16 GiB KVM guest outside the generation bound. It loaded only post-m1Ugyx once; the driver collected the output and added its refusal to the index. The completed archive is /workspaces/kprog-raw/aframe172/aframe172-000-result.tar.gz, and driver.done records completion. Raw input archive, context, canonical comparison, request identities and the indexed log are under /workspaces/kprog-raw/aframe172. Previous verdicts remain attached to their original B. post-zI4Shd is outside this step and was not regenerated or loaded.

Accepted / manifest totals, aframe168 fixed baseline carried forward; this candidate adds no acceptance:

| Application | Before | After |
| --- | ---: | ---: |
| bcc | 23/23 | 23/23 |
| cilium | 27/28 | 27/28 |
| katran | 1/1 | 1/1 |
| otel | 6/13 | 6/13 |
| tetragon | 66/115 | 66/115 |
| tracee | 137/169 | 137/169 |
| All | 260/349 | 260/349 |

Next step: map B7208 in the retained a6606c2c8b object and checker log to its P instruction and register provenance. The checker reports a scalar R2 memory operand. Restore a6606c2c8b in a new wt.sh task worktree and fix that measured lowering cause while preserving native semantics. Generate only post-m1Ugyx, compare it with this B using bsame.py, and claim/load only a changed B. This completed B has an indexed refusal and receives no further load. Land a future candidate when the named request gains acceptance.

Candidate and patch are saved under /workspaces/kprog-raw/worktrees-saved/kprog-aframe172-20261206T102921Z. The aframe172 worktree was removed after generation and packaging. No production change landed. Generation PID 58651, driver PID 61414 and cleanup PID 61227 completed; the transfer server is stopped after collection.

Blockers: post-m1Ugyx remains refused at B7208. No background verification job remains. No timing or paper work ran.
