# Copy/fill candidate verdicts, round 80

Candidate ea69159e6a441dd165e4c25ef44000c2b3d24e22 generated both named requests with matching start/end source identities and empty source diffs. Verification used the same commit. Both generations completed successfully. The earlier diagnostic and six focused test results remain in round79; this round performed no regeneration or reload.

| Request | Comparison with retained round75 B | Index decision | Verdict | Processed | First refusal |
| --- | --- | --- | --- | --- | --- |
| post-fg2gAp | different | reserved, then recorded | refused | 212719 | B126020: R9 scalar memory access |
| post-vGBOlO | different | retained | refused | 212719 | B126020: R9 scalar memory access |

The two candidate objects have the same executable identity, bc6e02dc5a3cef0774c593d9902925cd12f2e1a92497f1495a4e170fd4f134a6. One stock-checker load produced the indexed verdict; the second request reused it. The index key is 5466008f055ebf742f16d75e270b63beb095d022b755b2b210d5053b839c9a8b. Reported stack usage is 504 B. Earlier B at 425841821f remains refused at B128628 with processed=212189 and an 8-byte stack write at -520.

No named request gained acceptance. No production change landed. The candidate and its preceding six changes were saved through wt.sh drop copyhelper79 at /workspaces/kprog-raw/worktrees-saved/kprog-copyhelper79-20261205T210224Z, and the worktree was removed. Compiler intermediates under /var/tmp/kprog-tmp/copyhelper79 were removed after generation ended. Raw B, metadata, index receipts, comparisons and checker logs remain under /workspaces/kprog-raw/copyhelper79/. This receipt's evidence is under /workspaces/kprog-raw/copyhelper80/ and in evidence.tar.gz.

Inherited accepted/total counts before -> after, without a new census:
- copy/fill: 33/43 -> 33/43
- x86 Tracee: 7/8 -> 7/8
- x86 Tetragon: 0/2 -> 0/2
- arm64 Tracee: 26/31 -> 26/31
- arm64 Tetragon: 0/2 -> 0/2

Exact next step: restore the saved candidate in the next task worktree and map B126020's R9 scalar memory access to its source address/spill computation. Check whether IR lowering preserves the source pointer type on every reaching path; preserve any genuine semantic refusal. A changed B gets its own bsame comparison and indexed verdict. The completed B keeps this refusal without another load.

Background jobs: none. Blockers: neither named request has an acceptance; the measured cause is the scalar address at B126020. This session's requested verdict-and-save step is complete.
