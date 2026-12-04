# Native copy exit lowering

Tracee post-DtnFwf accepted/request count: 0/1 -> 0/1. Other applications keep their recorded verdicts; this continuation generated and loaded only this still-refused request.

The continuation resumed the arange25 worktree. B generated at 7a30fd4032 matched the retained dd9ae2e2f8 B, so its refusal was reused with zero loads (batch-003). Each subsequent distinct B received one vindex claim, one first load and a durable indexed verdict.

The candidate at 02d3feb669 distinguishes zero-byte and full-length copy exits and returns the native limit on the full-length exit. c962674c84 uses a constant enclosing iterator extent while retaining the native bound guard. 993402e903 carries the full-copy and zero-byte exits separately through register and flag lowering.

Design: kprog/docs/design.md:526-528 requires native pointer semantics to map one-to-one to the pointer operations already checked by the verifier. Each candidate preserves the copied bytes, consumed prefix, read choices, native register updates and exit flags.

02d3feb669 and c962674c84 each passed 49,152 copy differential cases and 131,072 boundary cases. 993402e903 passed 9,430,786 native-exit register, path, count and subtraction cases. Check logs and corresponding source harnesses are retained beside this receipt.

| Batch | Source commit | Verdict | Last B | Closest P | Processed | Max states | Total states | Peak states |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| batch-001 | 21d803b738091a90db2a9e428e4a1db4b411122f | refused | 28641 | 0x291c | 16777217 | 189 | 1459711 | 13618 |
| batch-002 | dd9ae2e2f8f07bdf263880fdf97808b6d1005501 | refused | 27379 | 0x259c | 16777217 | 150 | 1464004 | 13063 |
| batch-004 | 02d3feb669d4f33514009b3e747c3c085cd116de | refused | 23279 | 0x1b30 | 16777217 | 216 | 1483106 | 12930 |
| batch-005 | c962674c8480383c17757d69c2f4ce44d36fe01b | refused | 22502 | 0x102c | 16777217 | 204 | 1460109 | 13119 |
| batch-006 | 993402e903ca00dbac063f4d09fa8eb94eec57bc | refused | 28339 | 0x2860 | 16777217 | 190 | 1508615 | 13370 |

Source and verification provenance: verification.json; request and map context: context.json; executable comparison and claim records: batch-*-record.json. Complete retained B and source-generation inputs remain under /workspaces/kprog-raw/arange25.

The inherited and current candidate commits are listed in candidate-commits.txt. The named request has no acceptance gain, so these candidate changes remain unlanded and are saved with candidate.patch.
